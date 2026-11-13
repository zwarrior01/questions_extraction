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
       plant_body: Liverwort thallus and jointed horsetail shoot
       brief: experiments/figkit/briefs/plant_body.json
       ====================================================================== */
    D.register('plant_body', {
        title: "Liverwort thallus and jointed horsetail shoot",
        use_when: "NCERT Class 11 Plant Kingdom sections 3.2 and 3.3: identify gemma cups and rhizoids on a Marchantia-like liverwort or recognise a jointed Equisetum shoot with terminal strobilus. Neutral labels keep identification questions unanswered.",
        params: {
            kind: {"type": "string", "required": true, "enum": ["liverwort", "horsetail"], "desc": "Which complete plant body to draw; qualitative, not to scale"},
            labels: {"type": "boolean", "desc": "Show neutral letter leaders (default true)"}
        },
        parts: "body, cups, rhizoids, axis, branches, strobilus, labels",
        example: {"kind": "liverwort", "labels": true},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 400, H = p.kind === 'liverwort' ? 300 : 400;
            let body = '';
            const path = (d, fill = 'none', width = 2.2) => `<path d="${d}" style="fill:${fill};stroke:${cvar('ink')}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round"/>`;
            const neutral = 'var(--sticky-gray, #D9D2C3)';
            if (p.kind === 'liverwort') {
                // An oblique dorsal view exposes the fine, unbranched ventral rhizoids.
                let hairs = '';
                for (let i = 0; i < 13; i++) {
                    const x = 115 + i * 10, y = 164 + Math.sin(i * 0.7) * 9;
                    hairs += path(`M${x},${y} Q${x - 9},${y + 40} ${x + 3},${y + 67}`, 'none', 1.3);
                }
                body += part(id, 'rhizoids', hairs);
                body += part(id, 'body', path('M205,210 C181,201 166,190 150,177 C124,178 96,169 76,153 C58,139 55,122 66,113 C76,106 89,109 103,115 C79,95 74,76 87,67 C100,57 122,67 139,86 C140,65 154,55 169,63 C187,74 185,101 184,120 C195,127 206,132 216,136 C221,114 219,89 232,73 C245,56 265,55 272,69 C278,81 272,92 268,101 C287,82 307,79 319,89 C334,101 320,122 298,134 C319,130 338,141 330,154 C319,172 287,174 262,174 C245,185 230,201 205,210 Z', neutral));
                body += part(id, 'body', path('M205,204 Q199,163 178,141 Q155,122 124,97 M199,158 Q226,149 246,124 Q262,112 289,105', 'none', 1.3));
                let cups = '';
                [[164,124],[251,148]].forEach(([x,y]) => {
                    cups += path(`M${x-15},${y} Q${x-12},${y+18} ${x},${y+19} Q${x+12},${y+18} ${x+15},${y}`, neutral);
                    cups += `<ellipse cx="${x}" cy="${y}" rx="15" ry="6" style="fill:var(--sticky);stroke:${cvar('ink')}" stroke-width="2.2"/>`;
                    [[-6,0],[1,-2],[6,1]].forEach(([dx,dy]) => {
                        cups += `<ellipse cx="${x+dx}" cy="${y+dy}" rx="2.7" ry="1.7" style="fill:${cvar('ink')}"/>`;
                    });
                });
                body += part(id, 'cups', cups);
                if (p.labels !== false) body += part(id, 'labels',
                    tx(320,53,'P',{size:22}) + poly([[310,56],[278,56],[176,121]],'pencil',1.3)
                    + tx(321,252,'Q',{size:22}) + poly([[311,243],[271,243],[238,239]],'pencil',1.3));
            } else {
                let branches = '';
                [151,214,279].forEach((y,k) => {
                    [-1,1].forEach(side => {
                        [0,1].forEach(j => {
                            const dx = side * (68 + k*18 + j*8), dy = -49 + j*25;
                            const x2 = 200+dx, y2=y+dy;
                            branches += ln(200,y,x2,y2,'ink',2.2);
                            [0.35,0.65,0.88].forEach(t => {
                                const x=200+dx*t, yy=y+dy*t;
                                branches += ln(x-2,yy-3,x+2,yy+3,'ink',1.4);
                            });
                        });
                    });
                });
                body += part(id,'branches',branches);
                body += part(id,'axis',path('M195,97 L193,363 Q200,369 207,363 L205,97 Z',neutral)
                    + ln(198,109,198,358,'pencil',1.1) + ln(202,109,202,358,'pencil',1.1));
                let collars = '';
                [151,214,279,340].forEach(y => {
                    collars += path(`M191,${y+4} L190,${y-8} L195,${y-2} L199,${y-9} L203,${y-2} L208,${y-8} L209,${y+4} Z`,neutral,1.6);
                });
                body += part(id,'axis',collars);
                let cone = path('M200,28 C182,36 179,72 184,91 Q200,103 216,91 C221,72 218,36 200,28 Z',neutral);
                for (let y=43;y<=87;y+=10) cone += path(`M185,${y} Q200,${y+10} 215,${y} M193,${y+3} L193,${y+10} M207,${y+3} L207,${y+10}`,'none',1.2);
                body += part(id,'strobilus',cone);
                if (p.labels !== false) body += part(id,'labels',tx(310,64,'P',{size:22}) + poly([[300,62],[263,62],[217,67]],'pencil',1.3));
            }
            return figure(id, W, H, body, label, key([]));
        }
    });

    /* ======================================================================
       alternating_generations: Alternating multicellular plant generations
       brief: experiments/figkit/briefs/alternating_generations.json
       ====================================================================== */
    D.register('alternating_generations', {
        title: "Alternating multicellular plant generations",
        use_when: "Plant Kingdom NCERT Class 11 life-cycle patterns: show a haplodiplontic cycle with multicellular sporophyte and gametophyte, spores, gametes and zygote. Identify a missing meiosis or fertilisation transition without printing that answer.",
        params: {
            gap: {"type": "string", "required": true, "enum": ["spore_formation", "gamete_fusion"], "desc": "Which transition to replace by the letter X"}
        },
        parts: "sporophyte, spores, gametophyte, gametes, zygote, transitions, gap",
        example: {"gap": "spore_formation"},
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const W = 420, H = 510;
            let body = '';
            const cx = 250, left = 140, right = 360, hh = 30;
            const stages = [
                ['sporophyte', 'Sporophyte (2n)', 'multicellular', 55],
                ['spores', 'Spores (n)', '', 153],
                ['gametophyte', 'Gametophyte (n)', 'multicellular', 251],
                ['gametes', 'Gametes (n)', '', 349],
                ['zygote', 'Zygote (2n)', '', 447]
            ];
            stages.forEach(([name, text, sub, y]) => {
                const node = `<rect x="${left}" y="${y-hh}" width="${right-left}" height="${2*hh}" rx="14" style="fill:var(--sticky-gray, #D9D2C3);stroke:${cvar('ink')}" stroke-width="2.2"/>`
                    + tx(cx,y+(sub ? -3 : 7),text,{size:22,anchor:'middle'})
                    + (sub ? tx(cx,y+20,sub,{size:18,anchor:'middle',color:'pencil'}) : '');
                body += part(id,name,node);
            });
            let arrows = '';
            for (let i=0;i<stages.length-1;i++) arrows += arr(id,cx,stages[i][3]+hh+2,cx,stages[i+1][3]-hh-3,'ink',2.6);
            // The zygote grows into the next multicellular sporophyte.
            arrows += poly([[left-2,447],[55,447],[55,55],[left-25,55]],'ink',2.6)
                + arr(id,left-26,55,left-3,55,'ink',2.6);
            body += part(id,'transitions',arrows);
            const firstGap = p.gap === 'spore_formation';
            body += part(id,'gap',tx(280,firstGap ? 112 : 406,'X',{size:22})
                + tx(280,firstGap ? 406 : 112,firstGap ? 'Fusion' : 'Meiosis',{size:19}));
            return figure(id, W, H, body, label, key([]));
        }
    });

    /* @@TOOLS@@  (figkit.py new <tool> adds a tool's skeleton above this line) */

    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
