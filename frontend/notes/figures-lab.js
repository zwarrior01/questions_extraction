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

    /* @@TOOLS@@  (figkit.py new <tool> adds a tool's skeleton above this line) */

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
