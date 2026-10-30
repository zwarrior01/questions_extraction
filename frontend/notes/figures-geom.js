/* ==========================================================================
   Geometry kit (QXFigures pack), Classes 6–10. Load after figures-math5.js (it uses the maths drawing kit). Every
   picture moves to show WHY: pieces are cut, slid and turned, and nothing is stated that the motion does not show.
   The colour of a length or an angle in the picture is its colour in the working underneath.

     geometry  show:
       angle_measure        an angle and a protractor: the arc sweeps from one arm to the other and reads the size
       triangle_angle_sum   the corners slide to the top vertex, turned, and fill a straight line: a + b + c = 180°
       parallel_transversal an angle slides along the transversal onto its partner (corresponding), turns half a
                            turn onto it (alternate), or lands beside it on a straight line (co-interior)
       parallelogram_area   the triangle cut off one end slides to the other: a rectangle base × height
       triangle_area        a copy of the triangle turns half a turn and makes a parallelogram: half of base × height
       circle_area          the circle cut into slices unrolls into a near-rectangle πr long and r high
       pythagoras           a square of side a + b holds c² and four triangles; rearranged, it holds a², b² and the
                            four triangles as two a × b rectangles ((a + b)² = a² + 2ab + b²), so c² = a² + b²
   ========================================================================== */
(function (root) {
    'use strict';
    const inNode = typeof module !== 'undefined' && typeof require === 'function' && typeof document === 'undefined';
    const F = root.QXFigures || (inNode ? require('./figures.js') : null);
    if (!F || !F.math2) throw new Error('figures-geom.js needs the maths packs loaded first');
    const { num, checkParams } = F.kit;
    const { C, clamp, lerp, tx, rect, line, svgWrap } = F.math.kit;
    const { spans, ph, op2 } = F.math2.kit;
    const CA = ['#BFDBFE', '#2F5BB7'], CB = ['#FDE7B0', '#B7791F'], CC = ['#DDD6FE', '#7C3AED'], CR = ['#FECACA', '#C2402F'];
    const rad = d => d * Math.PI / 180;
    // a point at angle d (degrees, anticlockwise from the right, as in maths) and distance r from (cx, cy)
    const at = (cx, cy, r, d) => [cx + r * Math.cos(rad(d)), cy - r * Math.sin(rad(d))];
    function sector(cx, cy, r, d0, d1, col, o = 1, sw = 2) {
        if (o <= 0.01) return '';
        const [x0, y0] = at(cx, cy, r, d0), [x1, y1] = at(cx, cy, r, d1), big = ((d1 - d0) % 360 + 360) % 360 > 180 ? 1 : 0;
        return `<path d="M${num(cx, 1)},${num(cy, 1)} L${num(x0, 1)},${num(y0, 1)} A${r},${r} 0 ${big} 0 ${num(x1, 1)},${num(y1, 1)} Z" style="fill:${col[0]};stroke:${col[1]}" stroke-width="${sw}" stroke-linejoin="round"${op2(o)}/>`;
    }
    const poly = (pts, fill, stroke, sw = 2, extra = '') => `<path d="M${pts.map(p => `${num(p[0], 1)},${num(p[1], 1)}`).join(' L')} Z" style="fill:${fill};stroke:${stroke}" stroke-width="${sw}" stroke-linejoin="round"${extra}/>`;
    const deg = v => `${Math.round(v * 10) / 10}°`;

    const SHOWS = ['angle_measure', 'triangle_angle_sum', 'parallel_transversal', 'parallelogram_area', 'triangle_area', 'circle_area', 'pythagoras'];
    const ENDS = { angle_measure: 3.6, triangle_angle_sum: 5.2, parallel_transversal: 4.4, parallelogram_area: 4.6, triangle_area: 4.8, circle_area: 5.0, pythagoras: 8.8 };

    F.register('geometry', {
        title: 'Geometry kit: pieces are cut, slid and turned to show why angle and area facts are true',
        use_when: 'Classes 6–10 geometry. show: angle_measure (a, a protractor reads it), triangle_angle_sum (a, b: the corners '
            + 'slide to the top and fill a straight line), parallel_transversal (a = angle, relation corresponding | alternate | '
            + 'co_interior), parallelogram_area (base, height, slant), triangle_area (base, height, apex), circle_area (r, slices), '
            + 'pythagoras (a, b legs). Lengths and angles keep one colour in the picture and in the working.',
        subjects: ['Maths'],
        params: {
            show: { type: 'string', enum: SHOWS, required: true, desc: 'which picture' },
            a: { type: 'number', desc: 'an angle in degrees (angle_measure, triangle_angle_sum, parallel_transversal) or a leg (pythagoras)' },
            b: { type: 'number', desc: 'second angle (triangle_angle_sum) or second leg (pythagoras)' },
            relation: { type: 'string', enum: ['corresponding', 'alternate', 'co_interior'], desc: 'parallel_transversal: which pair' },
            base: { type: 'number', min: 1, max: 12, desc: 'parallelogram/triangle base' },
            height: { type: 'number', min: 1, max: 8, desc: 'parallelogram/triangle height' },
            slant: { type: 'number', min: 0, max: 6, desc: 'parallelogram: how far the top is shifted; triangle: where the apex sits along the base' },
            r: { type: 'number', min: 1, max: 20, desc: 'circle radius' },
            slices: { type: 'number', min: 8, max: 32, desc: 'circle_area: number of slices (even)' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'figure, working',
        example: { show: 'triangle_angle_sum', a: 50, b: 60 },
        validate(p) {
            const e = checkParams(this.params, p);
            if (e.length) return e;
            const need = { angle_measure: ['a'], triangle_angle_sum: ['a', 'b'], parallel_transversal: ['a'], parallelogram_area: ['base', 'height'], triangle_area: ['base', 'height'], circle_area: ['r'], pythagoras: ['a', 'b'] }[p.show];
            const miss = need.filter(k => p[k] == null);
            if (miss.length) return [`${p.show} needs ${miss.join(', ')}`];
            if (p.show === 'angle_measure' && !(p.a > 0 && p.a < 360)) e.push('angle_measure: a between 0 and 360');
            if (p.show === 'triangle_angle_sum' && !(p.a >= 15 && p.b >= 15 && p.a + p.b <= 165)) e.push('triangle_angle_sum: a, b ≥ 15° and a + b ≤ 165°');
            if (p.show === 'parallel_transversal' && !(p.a >= 25 && p.a <= 155)) e.push('parallel_transversal: a between 25° and 155°');
            if (p.show === 'pythagoras' && !(p.a >= 1 && p.b >= 1 && p.a <= 12 && p.b <= 12)) e.push('pythagoras: legs 1–12');
            if (p.show === 'circle_area' && p.slices != null && (p.slices % 2 || !Number.isInteger(p.slices))) e.push('slices must be an even whole number');
            return e;
        },
        animate: { param: 'at', end: p => (p.at == null ? 0 : ENDS[p.show]), label: 't', scroll: true },
        compute(p) {
            switch (p.show) {
                case 'angle_measure': { const a = p.a; return { angle: a, kind: a < 90 ? 'acute' : a === 90 ? 'right' : a < 180 ? 'obtuse' : a === 180 ? 'straight' : 'reflex' }; }
                case 'triangle_angle_sum': return { c: 180 - p.a - p.b, sum: 180 };
                case 'parallel_transversal': return { partner: p.relation === 'co_interior' ? 180 - p.a : p.a };
                case 'parallelogram_area': return { area: p.base * p.height };
                case 'triangle_area': return { area: p.base * p.height / 2 };
                case 'circle_area': return { area: Math.round(Math.PI * p.r * p.r * 100) / 100 };
                default: return { c: Math.round(Math.hypot(p.a, p.b) * 1000) / 1000, c2: p.a * p.a + p.b * p.b };
            }
        },
        render(p, id, label) {
            const W = 640, live = p.at != null, t = live ? p.at : ENDS[p.show];
            let g = '', H = 420;
            const say = (parts, o = 1) => spans(20, H - 26, parts, { size: 23, weight: 700, op: o });

            if (p.show === 'angle_measure') {
                // a protractor on the vertex; the reading arc sweeps from the first arm round to the second
                const a = p.a, cx = W / 2, cy = 270, R = 170, sw = ph(t, 0.6, 2.2);
                g += `<path d="M${cx - R},${cy} A${R},${R} 0 0 1 ${cx + R},${cy} Z" style="fill:#FFFFFF;stroke:${C.pencil}" stroke-width="1.5" opacity=".9"/>`;
                for (let d = 0; d <= 180; d += 10) { const [x1, y1] = at(cx, cy, R, d), [x2, y2] = at(cx, cy, R - (d % 30 ? 8 : 16), d); g += line(x1, y1, x2, y2, C.pencil, 1.2); if (d % 30 === 0) { const [lx, ly] = at(cx, cy, R - 30, d); g += tx(lx, ly + 5, String(d), { size: 13, anchor: 'middle', color: C.pencil }); } }
                const shown = a * sw;
                if (a > 180) g += sector(cx, cy, 70, 0, shown, CB, 1, 2); else g += sector(cx, cy, 90, 0, shown, CA, 1, 2);
                const [ex, ey] = at(cx, cy, R + 30, 0), [fx, fy] = at(cx, cy, R + 30, a);
                g += line(cx, cy, ex, ey, C.ink, 3.4) + line(cx, cy, fx, fy, C.ink, 3.4) + `<circle cx="${cx}" cy="${cy}" r="5" style="fill:${C.ink}"/>`;
                const [lx, ly] = at(cx, cy, a > 180 ? 96 : 116, shown / 2);
                g += tx(lx, ly + 7, deg(shown), { size: 22, anchor: 'middle', weight: 700, color: a > 180 ? CB[1] : CA[1], opacity: sw > 0 ? 1 : 0 });
                H = 380;
                if (t > 2.6) g += say([[deg(a), a > 180 ? CB[1] : CA[1]], [`: ${this.compute(p).kind} angle`, C.ink]], ph(t, 2.6, 3.0));
            } else if (p.show === 'triangle_angle_sum') {
                // corners a (left), b (right), c (top); a and b each turn half a turn and slide up to c: one straight line
                const A = p.a, B = p.b, Cg = 180 - A - B, base = 380;
                const hgt = base / (1 / Math.tan(rad(A)) + 1 / Math.tan(rad(B)));
                const s = Math.min(1, 230 / hgt), bw = base * s, h = hgt * s, x1 = (W - bw) / 2, y1 = 120 + h, x2 = x1 + bw, x3 = x1 + h / Math.tan(rad(A)), y3 = 120;
                H = y1 + 110;
                g += poly([[x1, y1], [x2, y1], [x3, y3]], '#FFFFFF', C.ink, 2.4);
                const r = 42, appear = ph(t, 0.3, 0.9), go1 = ph(t, 1.4, 2.4), go2 = ph(t, 2.6, 3.6);
                // the line through the top, parallel to the base
                g += line(x3 - 170, y3, x3 + 170, y3, C.pencil, 1.8, '6 5').replace('/>', `${op2(ph(t, 1.0, 1.4))}/>`);
                g += sector(x3, y3, r, 180 + A, 360 - B, CC, appear);
                g += sector(lerp(x1, x3, go1), lerp(y1, y3, go1), r, 0 + 180 * go1, A + 180 * go1, CA, appear);
                g += sector(lerp(x2, x3, go2), lerp(y1, y3, go2), r, 180 - B + 180 * go2, 180 + 180 * go2, CB, appear);
                const lab = (cx, cy, d, text, col, o) => { const [lx, ly] = at(cx, cy, r + 24, d); return tx(lx, ly + 6, text, { size: 17, anchor: 'middle', weight: 700, color: col, opacity: o }); };
                g += lab(x3, y3, 270 + (A - B) / 2, deg(Cg), CC[1], appear);
                g += lab(lerp(x1, x3, go1), lerp(y1, y3, go1), A / 2 + 180 * go1, deg(A), CA[1], appear);
                g += lab(lerp(x2, x3, go2), lerp(y1, y3, go2), 180 - B / 2 + 180 * go2, deg(B), CB[1], appear);
                const st = ph(t, 3.9, 4.4);
                if (st > 0) g += `<path d="M${x3 - r - 10},${y3} A${r + 10},${r + 10} 0 0 0 ${x3 + r + 10},${y3}" style="fill:none;stroke:${CR[1]}" stroke-width="3"${op2(st)}/>` + tx(x3 + r + 24, y3 + 24, '180°', { size: 18, weight: 700, color: CR[1], opacity: st });
                if (st > 0) g += say([[deg(A), CA[1]], [' + ', C.ink], [deg(B), CB[1]], [' + ', C.ink], [deg(Cg), CC[1]], [' = ', C.ink], ['180°', CR[1]]], st);
            } else if (p.show === 'parallel_transversal') {
                // two parallel lines and a transversal; one angle travels to its partner
                const phi = p.a, rel = p.relation || 'corresponding', Y1 = 140, Y2 = 290, cxT = W / 2 + 40, d = (Y2 - Y1) / Math.tan(rad(phi)), cxS = cxT - d;
                H = 430;
                g += line(40, Y1, 600, Y1, C.ink, 2.4) + line(40, Y2, 600, Y2, C.ink, 2.4);
                g += `<path d="M574,${Y1 - 6} l10,6 l-10,6 M564,${Y1 - 6} l10,6 l-10,6 M574,${Y2 - 6} l10,6 l-10,6 M564,${Y2 - 6} l10,6 l-10,6" style="fill:none;stroke:${C.ink}" stroke-width="2"/>`;
                const ext = 80, [ux, uy] = [Math.cos(rad(phi)), -Math.sin(rad(phi))];
                g += line(cxS - ux * ext, Y2 - uy * ext, cxT + ux * ext, Y1 + uy * ext, C.ink, 2.4);
                const r = 38;
                // the partner, at the bottom crossing, and the moving one from the top crossing
                const pairs = { corresponding: { top: [0, phi], bot: [0, phi], turn: 0 }, alternate: { top: [180, 180 + phi], bot: [0, phi], turn: 180 }, co_interior: { top: [180 + phi, 360], bot: [0, phi], turn: 0 } }[rel];
                const ap = ph(t, 0.3, 0.9), mv = ph(t, 1.4, 2.8), col2 = rel === 'co_interior' ? CB : CA;
                g += sector(cxS, Y2, r, pairs.bot[0], pairs.bot[1], CA, ap);
                g += sector(cxT, Y1, r, pairs.top[0], pairs.top[1], col2, ap * 0.45);   // where it came from
                g += sector(lerp(cxT, cxS, mv), lerp(Y1, Y2, mv), r, pairs.top[0] + pairs.turn * mv, pairs.top[1] + pairs.turn * mv, col2, ap);
                const span = pairs.top[1] - pairs.top[0], [lx, ly] = at(lerp(cxT, cxS, mv), lerp(Y1, Y2, mv), r + 18, pairs.top[0] + pairs.turn * mv + span / 2);
                g += tx(lx, ly + 6, deg(span), { size: 17, anchor: 'middle', weight: 700, color: col2[1], opacity: ap });
                const [bx, by] = at(cxS, Y2, r + 18, phi / 2);
                if (rel === 'co_interior') g += tx(bx, by + 6, deg(phi), { size: 17, anchor: 'middle', weight: 700, color: CA[1], opacity: ap });
                const fin = ph(t, 3.0, 3.5);
                if (rel === 'co_interior') {
                    if (fin > 0) g += `<path d="M${num(cxS + ux * (r + 8), 1)},${num(Y2 + uy * (r + 8), 1)} A${r + 8},${r + 8} 0 0 1 ${num(cxS - ux * (r + 8), 1)},${num(Y2 - uy * (r + 8), 1)}" style="fill:none;stroke:${CR[1]}" stroke-width="3"${op2(fin)}/>`;
                    g += say([[deg(180 - phi), CB[1]], [' + ', C.ink], [deg(phi), CA[1]], [' = ', C.ink], ['180°', CR[1]]], fin);
                } else g += say([[deg(phi), CA[1]], [' = ', C.ink], [deg(phi), CA[1]], [rel === 'alternate' ? '  (half a turn)' : '  (slid along)', C.pencil]], fin);
            } else if (p.show === 'parallelogram_area') {
                // cut the triangle off the left end, slide it to the right end: a rectangle
                const b = p.base, h = p.height, sl = p.slant == null ? Math.min(2, b - 1) : p.slant, U = Math.min(36, 460 / (b + sl), 220 / h);
                const x0 = (W - (b + sl) * U) / 2, y0 = 110, yb = y0 + h * U;
                H = yb + 110;
                for (let k = 0; k <= b + sl; k++) g += line(x0 + k * U, y0, x0 + k * U, yb, '#E6DDC3', 0.8, null);
                for (let k = 0; k <= h; k++) g += line(x0, y0 + k * U, x0 + (b + sl) * U, y0 + k * U, '#E6DDC3', 0.8, null);
                const cut = ph(t, 0.8, 1.3), mv = ph(t, 1.6, 2.8);
                // the body (from the height line to the right side) and the moving triangle
                g += poly([[x0 + sl * U, y0], [x0 + (b + sl) * U, y0], [x0 + b * U, yb], [x0 + sl * U, yb]], CA[0], CA[1], 2);
                const dx = b * U * mv;
                g += poly([[x0 + dx, yb], [x0 + sl * U + dx, y0], [x0 + sl * U + dx, yb]], CB[0], CB[1], 2);
                g += line(x0 + sl * U, y0, x0 + sl * U, yb, CR[1], 2.6, '6 4').replace('/>', `${op2(cut)}/>`);
                g += tx(x0 + sl * U + b * U / 2, yb + 26, `base ${b}`, { size: 18, anchor: 'middle', weight: 700, color: CA[1] });
                g += tx(x0 + sl * U - 10, y0 + h * U / 2 + 6, `height ${h}`, { size: 18, anchor: 'end', weight: 700, color: CR[1], opacity: cut });
                const fin = ph(t, 3.2, 3.7);
                g += say([['Area = ', C.ink], [String(b), CA[1]], [' × ', C.ink], [String(h), CR[1]], [` = ${b * h} squares`, C.good]], fin);
            } else if (p.show === 'triangle_area') {
                // a copy turns half a turn about the middle of one side and makes a parallelogram; the triangle is half of it
                const b = p.base, h = p.height, ap = p.slant == null ? b / 3 : Math.min(p.slant, b), U = Math.min(34, 440 / (2 * b), 220 / h);
                const x0 = (W - 2 * b * U) / 2 + 20, yb = 110 + h * U, A0 = [x0, yb], B0 = [x0 + b * U, yb], P0 = [x0 + ap * U, yb - h * U];
                H = yb + 110;
                g += poly([A0, B0, P0], CA[0], CA[1], 2.4);
                // half a turn about the midpoint M of side B0–P0
                const M = [(B0[0] + P0[0]) / 2, (B0[1] + P0[1]) / 2], turn = ph(t, 0.8, 2.4), co = ph(t, 0.5, 0.8), ang = Math.PI * turn;
                const rot = pt => { const x = pt[0] - M[0], y = pt[1] - M[1]; return [M[0] + x * Math.cos(ang) - y * Math.sin(ang), M[1] + x * Math.sin(ang) + y * Math.cos(ang)]; };
                g += poly([A0, B0, P0].map(rot), CB[0], CB[1], 2.4, op2(co * 0.95));
                g += line(P0[0], P0[1], P0[0], yb, CR[1], 2.4, '6 4').replace('/>', `${op2(ph(t, 2.6, 3.0))}/>`);
                g += tx((A0[0] + B0[0]) / 2, yb + 26, `base ${b}`, { size: 18, anchor: 'middle', weight: 700, color: CA[1] }) + tx(P0[0] - 10, yb - h * U / 2 + 6, `height ${h}`, { size: 18, anchor: 'end', weight: 700, color: CR[1], opacity: ph(t, 2.6, 3.0) });
                const fin = ph(t, 3.4, 3.9);
                g += say([['Area = ½ × ', C.ink], [String(b), CA[1]], [' × ', C.ink], [String(h), CR[1]], [` = ${b * h / 2}`, C.good], ['  (half the parallelogram)', C.pencil]], fin);
            } else if (p.show === 'circle_area') {
                // slices of the circle; the top half and the bottom half interleave into a near-rectangle
                const n = p.slices || 16, rr = p.r, R = 74, span = 360 / n, c = 2 * R * Math.sin(Math.PI / n);
                const cx = W / 2, cy = 120, x0 = (W - (n / 2) * c) / 2 - c / 4, yT = 250, yB = yT + R * Math.cos(Math.PI / n);
                H = yB + 120;
                const mv = ph(t, 1.0, 3.0);
                for (let i = 0; i < n; i++) {
                    const mid = (i + 0.5) * span, top = mid < 180, k = top ? Math.floor((180 - mid) / span) : Math.floor((mid - 180) / span);
                    const tgt = top ? [x0 + c / 2 + k * c, yB] : [x0 + c + k * c, yT], aTo = top ? 90 : 270;
                    let da = aTo - mid; while (da > 180) da -= 360; while (da < -180) da += 360;
                    const a = mid + da * mv, X = lerp(cx, tgt[0], mv), Y = lerp(cy, tgt[1], mv);
                    g += sector(X, Y, R, a - span / 2, a + span / 2, top ? CA : CB, 1, 1.2);
                }
                g += line(cx, cy, cx + R, cy, CR[1], 2.4).replace('/>', `${op2(1 - mv)}/>`) + tx(cx + R / 2, cy - 6, 'r', { size: 16, anchor: 'middle', weight: 700, color: CR[1], opacity: 1 - mv });
                const lo = ph(t, 3.2, 3.7), xl = x0 + c / 4, xr = x0 + c / 4 + (n / 2) * c;
                if (lo > 0) {
                    g += `<g${op2(lo)}><path d="M${num(xl, 1)},${yT - 14} v-8 H${num(xr, 1)} v8" style="fill:none;stroke:${CA[1]}" stroke-width="2.4"/>${tx((xl + xr) / 2, yT - 30, 'half the circle round: π × r', { size: 17, anchor: 'middle', weight: 700, color: CA[1] })}`
                        + `${line(xr + 16, yT, xr + 16, yB, CR[1], 2.4)}${tx(xr + 24, (yT + yB) / 2 + 6, 'r', { size: 18, weight: 700, color: CR[1] })}</g>`;
                }
                const fin = ph(t, 3.9, 4.4);
                g += say([['Area ≈ ', C.ink], ['π × ' + rr, CA[1]], [' × ', C.ink], [String(rr), CR[1]], [` = π × ${rr}² ≈ ${this.compute(p).area}`, C.good]], fin);
            } else {
                // the whole argument in one square of side a + b:
                //   before: c² and four triangles fill it            (a + b)² = c² + 4 triangles
                //   after:  a², b² and two a × b rectangles fill it   (a + b)² = a² + b² + 2 × a × b
                //   the four triangles are the two rectangles, so c² = a² + b²
                const a = p.a, b = p.b, S = a + b, U = Math.min(240 / S, 40), x0 = (W - S * U) / 2 + 10, y0 = 96, P = (x, y) => [x0 + x * U, y0 + y * U];
                H = y0 + S * U + 178;
                const meet = F.math4.meet, CT = ['#CFFAFE', '#0E7490'];
                const mv = ph(t, 2.4, 4.0);
                const tris = [
                    { pts: [[0, 0], [a, 0], [0, b]], d: [0, a] },
                    { pts: [[S, 0], [S, a], [a, 0]], d: [0, 0] },
                    { pts: [[S, S], [b, S], [S, a]], d: [-b, 0] },
                    { pts: [[0, S], [0, b], [b, S]], d: [a, -b] }
                ];
                g += rect(x0, y0, S * U, S * U, '#FFFFFF', C.ink, 2.4);
                // before: the tilted c² square; "c × c" forms inside it from two of the c sides
                const hole = 1 - ph(t, 2.1, 2.4), after = ph(t, 4.1, 4.5);
                g += poly([P(a, 0), P(S, a), P(b, S), P(0, b)], CC[0], CC[1], 2, op2(hole));
                if (hole > 0) g += `<g${op2(hole)}>${meet(t, 0.3, P(a / 2, b / 2), P(b / 2, (b + S) / 2), P(S / 2, S / 2), 'c', 'c', CC[1], CC[1], 'c²', CC[1], 24)}</g>`;
                // after: a² top left, b² bottom right, and two a × b rectangles made of two triangles each
                g += rect(x0, y0, a * U, a * U, CA[0], CA[1], 2, op2(after)) + rect(x0 + a * U, y0 + a * U, b * U, b * U, CR[0], CR[1], 2, op2(after));
                tris.forEach(tr => {
                    const q = tr.pts.map(([x, y]) => P(x + tr.d[0] * mv, y + tr.d[1] * mv)), mid = (u, v) => [(u[0] + v[0]) / 2, (u[1] + v[1]) / 2];
                    g += poly(q, '#F3F4F6', 'none', 0);
                    g += line(...q[0], ...q[1], CA[1], 3.6) + line(...q[0], ...q[2], CR[1], 3.6) + line(...q[1], ...q[2], CC[1], 3.6);
                    const cen = [(q[0][0] + q[1][0] + q[2][0]) / 3, (q[0][1] + q[1][1] + q[2][1]) / 3];
                    [[mid(q[0], q[1]), 'a', CA[1]], [mid(q[0], q[2]), 'b', CR[1]], [mid(q[1], q[2]), 'c', CC[1]]].forEach(([m, l, col]) => {
                        g += tx(lerp(m[0], cen[0], 0.32), lerp(m[1], cen[1], 0.32) + 5, l, { size: 14, anchor: 'middle', weight: 700, color: col, opacity: 1 - after * 0.6 });
                    });
                });
                // the two rectangles, outlined once the triangles have paired up
                const rectO = ph(t, 5.4, 5.8);
                g += rect(x0 + a * U, y0, b * U, a * U, 'none', CT[1], 3, ` stroke-dasharray="7 4"${op2(rectO)}`) + rect(x0, y0 + a * U, a * U, b * U, 'none', CT[1], 3, ` stroke-dasharray="7 4"${op2(rectO)}`);
                // the sides of the big square, marked piece by piece (before: top a then b, left b then a; after: every
                // side a then b), so each region can take its two sides
                const mark = (x1, y1, x2, y2, l, col, o, out) => {
                    if (o <= 0.01) return '';
                    const horiz = y1 === y2, mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
                    return `<g${op2(o)}>${line(x1, y1, x2, y2, col, 3.2)}${tx(horiz ? mx : mx + out, horiz ? my + out + 6 : my + 6, l, { size: 17, anchor: horiz ? 'middle' : out < 0 ? 'end' : 'start', weight: 700, color: col })}</g>`;
                };
                const bo = ph(t, 1.0, 1.4) * (1 - after), ao = after;
                const T0 = y0 - 10, L0 = x0 - 10, B0 = y0 + S * U + 10, R0 = x0 + S * U + 10;
                g += mark(x0, T0, x0 + a * U, T0, 'a', CA[1], bo, -12) + mark(x0 + a * U, T0, x0 + S * U, T0, 'b', CR[1], bo, -12);
                g += mark(L0, y0, L0, y0 + b * U, 'b', CR[1], bo, -8) + mark(L0, y0 + b * U, L0, y0 + S * U, 'a', CA[1], bo, -8);
                g += mark(x0, T0, x0 + a * U, T0, 'a', CA[1], ao, -12) + mark(x0 + a * U, T0, x0 + S * U, T0, 'b', CR[1], ao, -12);
                g += mark(L0, y0, L0, y0 + a * U, 'a', CA[1], ao, -8) + mark(L0, y0 + a * U, L0, y0 + S * U, 'b', CR[1], ao, -8);
                g += mark(x0, B0, x0 + a * U, B0, 'a', CA[1], ao, 18) + mark(x0 + a * U, B0, x0 + S * U, B0, 'b', CR[1], ao, 18);
                g += mark(R0, y0, R0, y0 + a * U, 'a', CA[1], ao, 8) + mark(R0, y0 + a * U, R0, y0 + S * U, 'b', CR[1], ao, 8);
                // each region forms from its two sides: a × a, b × b, then b × a and a × b in the rectangles
                let mq = '';
                if (after > 0) {
                    const fs = n => Math.max(13, Math.min(22, n * U / 3));
                    mq += meet(t, 4.4, [x0 + a * U / 2, T0 - 12], [L0 - 12, y0 + a * U / 2], [x0 + a * U / 2, y0 + a * U / 2], 'a', 'a', CA[1], CA[1], 'a²', CA[1], fs(a));
                    mq += meet(t, 4.4, [x0 + a * U + b * U / 2, B0 + 18], [R0 + 12, y0 + a * U + b * U / 2], [x0 + a * U + b * U / 2, y0 + a * U + b * U / 2], 'b', 'b', CR[1], CR[1], 'b²', CR[1], fs(b));
                    mq += meet(t, 5.8, [x0 + a * U + b * U / 2, T0 - 12], [R0 + 12, y0 + a * U / 2], [x0 + a * U + b * U / 2, y0 + a * U / 2], 'b', 'a', CR[1], CA[1], 'ab', CT[1], fs(Math.min(a, b)));
                    mq += meet(t, 5.8, [x0 + a * U / 2, B0 + 18], [L0 - 12, y0 + a * U + b * U / 2], [x0 + a * U / 2, y0 + a * U + b * U / 2], 'a', 'b', CA[1], CR[1], 'ab', CT[1], fs(Math.min(a, b)));
                }
                g += mq;
                // the working: what fills the square before, what fills it after, and why c² = a² + b²
                const l1 = ph(t, 1.6, 2.0), l2 = ph(t, 7.2, 7.6), l3 = ph(t, 7.8, 8.2);
                g += spans(20, H - 94, [['(a + b)² = ', C.ink], ['c²', CC[1]], [' + 4 triangles', '#6B7280']], { size: 21, weight: 700, op: l1 });
                g += spans(20, H - 62, [['(a + b)² = ', C.ink], ['a²', CA[1]], [' + ', C.ink], ['b²', CR[1]], [' + ', C.ink], ['2 × a × b', CT[1]], ['   (the 4 triangles)', '#6B7280']], { size: 21, weight: 700, op: l2 });
                g += spans(20, H - 26, [['so ', C.ink], ['c²', CC[1]], [' = ', C.ink], ['a²', CA[1]], [' + ', C.ink], ['b²', CR[1]], [`:  ${a * a + b * b} = ${a * a} + ${b * b},  c = ${this.compute(p).c}`, C.good]], { size: 22, weight: 700, op: l3 });
            }
            return svgWrap(id, W, H, g, label || p.show.replace(/_/g, ' '));
        }
    });

    F.geom = { SHOWS };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
