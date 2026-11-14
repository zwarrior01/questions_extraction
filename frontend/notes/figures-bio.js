/* ==========================================================================
   Biology figure tools for QXFigures (load after figures.js).

   Same contract as the core tools: a model picks a tool and fills small
   params, code checks them and draws the figure. The drawings are exam-style
   labelled line diagrams (what a student is asked to reproduce), drawn from
   the anatomy itself; the NCERT figure is only the checklist of parts and
   labels, never traced.

     anatomy               labelled organ-system diagrams, one "base" drawing
                           per organ system (human_respiratory_system, …)
     breathing_mechanism   inspiration / expiration, side view of the thorax
     gas_exchange_circuit  alveolus → heart → body tissues, with pO₂ / pCO₂
     layered_section       a wall in section: alveolus + capillary, membranes

   Labelled tools take label_mode: "text" (default), "numbers" (1, 2, 3 … for
   "identify the part" questions; the answer key is QXFigures.bio.answerKey)
   or "blank" (empty boxes to fill in).
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.register) throw new Error('figures-bio.js needs figures.js loaded first');
    const { esc, num, checkParams, defs, texToSvg } = F.kit;
    const sup = F.kit.superscripts || (t => t);   // 10⁻⁶, K⁻¹: raised digits (the handwriting font has no superscript glyphs)

    // tissue colours: CSS tokens (notes.css defines light and dark values), with fallbacks for pages without it
    const C = {
        line: 'var(--bio-line, #6E3B47)', tissue: 'var(--bio-tissue, #F2B3C1)', tissue2: 'var(--bio-tissue-2, #FAD9E0)',
        oxy: 'var(--bio-oxy, #C62D58)', deoxy: 'var(--bio-deoxy, #6DB3E6)', fluid: 'var(--bio-fluid, #DCEFFA)',
        bone: 'var(--bio-bone, #F4E1BD)', membrane: 'var(--bio-membrane, #E3AA1E)', pfluid: 'var(--bio-pfluid, #FFF1B8)',
        cell: 'var(--bio-cell, #F3E8A2)', basement: 'var(--bio-basement, #FBF6DE)', nucleus: 'var(--bio-nucleus, #8B5A9C)',
        muscle: 'var(--bio-muscle, #B8404C)', rbc: 'var(--bio-rbc, #D9435F)', rbc2: 'var(--bio-rbc-2, #F08A9C)',
        plasma: 'var(--bio-plasma, #FCE3E3)',
        // microbes, protists, fungi, viruses (figures-bio-diversity.js)
        bact: 'var(--bio-bact, #D9B25C)', cyto: 'var(--bio-cyto, #CFE6B8)', chloro: 'var(--bio-chloro, #5E9E3C)',
        sheath: 'var(--bio-sheath, #CFE9F7)', hypha: 'var(--bio-hypha, #EFE2C4)', cap: 'var(--bio-cap, #C8623B)',
        gill: 'var(--bio-gill, #EDC3A5)', capsid: 'var(--bio-capsid, #A6CE63)', phage: 'var(--bio-phage, #B8A3DC)',
        slime: 'var(--bio-slime, #C8703E)', theca: 'var(--bio-theca, #D8B77C)', spot: 'var(--bio-spot, #D63A2F)',
        label: 'var(--ink, #22357A)', leader: 'var(--pencil, #6B6F7A)', hl: 'var(--amber, #A86A12)', paper: 'var(--paper, #FCFAF4)'
    };
    const COL = { ink: 'var(--ink)', v: 'var(--fig-v)', a: 'var(--fig-a)', amber: 'var(--amber)', green: 'var(--green)', pencil: 'var(--pencil)' };
    const LABEL_MODES = ['text', 'numbers', 'blank'];
    const rad = d => d * Math.PI / 180;
    const pt = p => `${num(p[0], 1)},${num(p[1], 1)}`;
    const poly = pts => 'M' + pts.map(pt).join(' L');

    // multi-line text ("\n"), "_2" subscripts; y is the first baseline, or the block's centre with middle: true
    function tx(x, y, s, o = {}) {
        const size = o.size || 17, lines = String(s).split('\n'), lh = size * 1.18;
        const y0 = o.middle ? y - (lines.length - 1) * lh / 2 + size * 0.32 : y;
        return `<text x="${num(x, 1)}" y="${num(y0, 1)}" font-size="${size}"${o.anchor ? ` text-anchor="${o.anchor}"` : ''}${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${o.color || C.label}">`
            + lines.map((l, i) => `<tspan x="${num(x, 1)}"${i ? ` dy="${num(lh, 1)}"` : ''}>${sup(sub(l, size))}</tspan>`).join('') + '</text>';
    }
    // "_2" → a subscript moved by an explicit dy (baseline-shift drops too far in handwriting fonts and leaves a gap);
    // "*Nostoc*" → italic (scientific names); $...$ → LaTeX
    function sub(s, size) {
        const d = num(size * 0.28, 1);
        const subs = t => String(t).split(/_(\w+)/).map((part, k) => k % 2
            ? `<tspan dy="${d}" font-size="${num(size * 0.7, 1)}">${esc(part)}</tspan>`
            : (k ? `<tspan dy="-${d}">${esc(part)}</tspan>` : esc(part))).join('');
        const plain = t => String(t).split(/\*([^*]+)\*/).map((part, k) => k % 2 ? `<tspan font-style="italic">${subs(part)}</tspan>` : subs(part)).join('');
        // $...$ is LaTeX (same renderer as the core figure labels)
        return String(s).split(/(\$[^$]+\$)/).map((part, k) => k % 2 ? texToSvg(part.slice(1, -1)).svg : plain(part)).join('');
    }
    const arrow = (id, a, b, c = 'ink', w = 2) =>
        `<line x1="${num(a[0], 1)}" y1="${num(a[1], 1)}" x2="${num(b[0], 1)}" y2="${num(b[1], 1)}" style="stroke:${COL[c]}" stroke-width="${w}" stroke-linecap="round" marker-end="url(#${id}-${c})"/>`;
    const carrow = (id, d, c = 'ink', w = 2) => `<path d="${d}" style="fill:none;stroke:${COL[c]}" stroke-width="${w}" stroke-linecap="round" marker-end="url(#${id}-${c})"/>`;
    // a tube: dark outline stroke under a coloured core (vessels, bronchi)
    const tube = (d, core, w = 12, extra = '') =>
        `<path d="${d}" style="fill:none;stroke:${C.line}" stroke-width="${w + 3}" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" style="fill:none;stroke:${core}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;

    // label font of every biology figure: one switch (a textbook sans would be "Inter, 'Segoe UI', system-ui, sans-serif")
    const LABEL_FONT = 'Kalam, Caveat, cursive';
    const HAND_FONT = 'Kalam, Caveat, cursive';   // for parts meant to look handwritten
    function figure(id, W, H, body, label, key) {
        // own gentle wobble filter per figure (sized to this viewBox), plus the shared arrow markers
        return `<svg data-fig="${esc(id)}" class="fig-bio" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(label)}" font-family="${LABEL_FONT}">${defs(id)}`
            + `<defs><filter id="${id}-wob" filterUnits="userSpaceOnUse" x="-20" y="-20" width="${W + 40}" height="${H + 40}"><feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="1" seed="5" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="1.4"/></filter></defs>`
            + (key && key.length ? `<metadata data-answer-key="${esc(JSON.stringify(key))}"></metadata>` : '')
            + body + '</svg>';
    }

    /* --------------------------------------------------------------------------
       Leader labels, textbook style: a column of names on each side, each joined
       to its part by a thin line (short horizontal run, then straight to the
       part). Labels keep their parts' top-to-bottom order, so leaders never cross
       inside a column; they are pushed apart when they would touch.
         items: {part, text, at: [[x, y], …], side: left|right|bottom|top}
         o: {id, left, right, top, bottom, bottomY, topY, size, mode, highlight}
       -------------------------------------------------------------------------- */
    function leaders(items, o) {
        const size = o.size || 16, lh = size * 1.18, gap = o.gap == null ? 7 : o.gap;
        const mode = o.mode || 'text', hl = new Set(o.highlight || []);
        const height = i => mode === 'text' ? String(i.text).split('\n').length * lh : Math.max(lh, 22);
        const cols = {};
        ['left', 'right'].forEach(side => {
            const L = items.filter(i => i.side === side)
                .map(i => Object.assign({}, i, { h: height(i), cy: i.ly != null ? i.ly : i.at[0][1] }))
                .sort((a, b) => a.cy - b.cy);
            const down = () => { for (let k = 1; k < L.length; k++) L[k].cy = Math.max(L[k].cy, L[k - 1].cy + (L[k - 1].h + L[k].h) / 2 + gap); };
            down();
            const last = L[L.length - 1];
            if (last && last.cy + last.h / 2 > o.bottom) {
                last.cy = o.bottom - last.h / 2;
                for (let k = L.length - 2; k >= 0; k--) L[k].cy = Math.min(L[k].cy, L[k + 1].cy - (L[k].h + L[k + 1].h) / 2 - gap);
            }
            if (L[0] && L[0].cy - L[0].h / 2 < o.top) { L[0].cy = o.top + L[0].h / 2; down(); }
            cols[side] = L;
        });
        const flat = items.filter(i => i.side === 'bottom' || i.side === 'top').map(i => Object.assign({}, i)).sort((a, b) => (a.lx || a.at[0][0]) - (b.lx || b.at[0][0]));
        // numbering follows reading order: left column, then the bottom/top row, then the right column
        const order = [...cols.left, ...flat, ...cols.right];
        order.forEach((i, k) => { i.n = k + 1; });
        const key = order.map(i => ({ n: i.n, part: i.part, text: String(i.text).replace(/\n/g, ' ') }));
        let out = '';
        order.forEach(i => {
            const on = hl.has(i.part), lc = on ? C.hl : C.leader, tc = on ? C.hl : C.label, sw = on ? 1.8 : 1.1;
            const line = pts => `<polyline points="${pts.map(pt).join(' ')}" style="fill:none;stroke:${lc}" stroke-width="${sw}" stroke-linejoin="round"/>`;
            const dots = i.at.map(a => `<circle class="dot" cx="${num(a[0], 1)}" cy="${num(a[1], 1)}" r="${on ? 2.8 : 2.1}" style="fill:${lc}"/>${on ? `<circle cx="${num(a[0], 1)}" cy="${num(a[1], 1)}" r="9" style="fill:none;stroke:${C.hl}" stroke-width="2" opacity="0.8"/>` : ''}`).join('');
            let g = '', lx, ly, anchor, edge;
            if (i.side === 'left' || i.side === 'right') {
                const left = i.side === 'left';
                edge = left ? o.left : o.right;
                const ex = left ? edge + 5 : edge - 5, kx = left ? ex + 14 : ex - 14;
                g += i.at.map(a => line([[ex, i.cy], [kx, i.cy], a])).join('');
                lx = edge; ly = i.cy; anchor = left ? 'end' : 'start';
            } else {
                const bottom = i.side === 'bottom';
                lx = i.lx != null ? i.lx : i.at[0][0];
                ly = bottom ? o.bottomY : o.topY;
                const tipY = bottom ? ly - size * 0.95 : ly + (mode === 'text' ? String(i.text).split('\n').length * lh - size * 0.7 : 14);
                g += i.at.map(a => line([[lx, tipY], a])).join('');
                anchor = 'middle';
            }
            if (mode === 'text') {
                const ls = String(i.text).split('\n'), lines = ls.length;
                const y = (i.side === 'left' || i.side === 'right') ? ly - (lines - 1) * lh / 2 + size * 0.32 : ly;
                // a generous invisible tap target behind the label (fingers miss thin handwriting)
                const w = Math.max(...ls.map(l => l.replace(/_/g, '').length)) * size * 0.53 + 12, h = lines * lh + 8;
                const x0 = anchor === 'end' ? lx - w + 4 : anchor === 'start' ? lx - 4 : lx - w / 2;
                const y0 = (i.side === 'left' || i.side === 'right') ? ly - h / 2 : y - size * 0.95 - 4;
                g += `<rect class="hit" x="${num(x0, 1)}" y="${num(y0, 1)}" width="${num(w, 1)}" height="${num(h, 1)}" rx="6" style="fill:transparent"/>`;
                g += tx(lx, y, i.text, { size, anchor, color: tc, weight: on ? 700 : null });
            } else if (mode === 'numbers') {
                const cx = anchor === 'end' ? lx - 11 : anchor === 'start' ? lx + 11 : lx, cy = anchor === 'middle' ? ly - size * 0.35 : ly;
                g += `<circle cx="${num(cx, 1)}" cy="${num(cy, 1)}" r="11.5" style="fill:${C.paper};stroke:${tc}" stroke-width="1.6"/>`
                    + `<text x="${num(cx, 1)}" y="${num(cy + 5.5, 1)}" font-size="16" font-weight="700" text-anchor="middle" font-family="Inter, system-ui, sans-serif" style="fill:${tc}">${i.n}</text>`;
            } else {
                const w = 96, x0 = anchor === 'end' ? lx - w : anchor === 'start' ? lx : lx - w / 2, y0 = (anchor === 'middle' ? ly - size * 0.35 : ly) - 11;
                g += `<rect x="${num(x0, 1)}" y="${num(y0, 1)}" width="${w}" height="22" rx="3" style="fill:${C.paper};stroke:${tc}" stroke-width="1.3" stroke-dasharray="4 3"/>`;
            }
            out += `<g data-figpart="${o.id}:${esc(i.part)}" class="fig-label${on ? ' is-hl' : ''}">${g}${dots}</g>`;
        });
        return { svg: out, key };
    }

    /* ---- small geometry helpers --------------------------------------------- */
    const bez = (p0, p1, p2, p3, t) => {
        const u = 1 - t;
        return [u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0],
            u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]];
    };
    const bezTan = (p0, p1, p2, p3, t) => {
        const u = 1 - t;
        return [3 * u * u * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0]),
            3 * u * u * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1])];
    };
    const qbez = (p0, p1, p2, t) => [(1 - t) * (1 - t) * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) * (1 - t) * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]];
    const qtan = (p0, p1, p2, t) => [2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0]), 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])];
    const unit = v => { const L = Math.hypot(v[0], v[1]) || 1; return [v[0] / L, v[1] / L]; };
    const ang = v => Math.atan2(v[1], v[0]) * 180 / Math.PI;
    const nearest = (pts, q) => pts.reduce((b, p) => (Math.hypot(p[0] - q[0], p[1] - q[1]) < Math.hypot(b[0] - q[0], b[1] - q[1]) ? p : b), pts[0]);
    // smooth curve through control points (Catmull-Rom), sampled densely: used for walls that get offset layers
    function spline(ctrl, per = 14) {
        const out = [];
        for (let i = 0; i < ctrl.length - 1; i++) {
            const p0 = ctrl[Math.max(0, i - 1)], p1 = ctrl[i], p2 = ctrl[i + 1], p3 = ctrl[Math.min(ctrl.length - 1, i + 2)];
            for (let k = 0; k < per; k++) {
                const t = k / per, t2 = t * t, t3 = t2 * t;
                out.push([0, 1].map(j => 0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2 + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)));
            }
        }
        out.push(ctrl[ctrl.length - 1].slice());
        return out;
    }
    // normals of a polyline: (ty, −tx) points to the outside for a path drawn clockwise on screen
    function normals(pts) {
        return pts.map((p, i) => {
            const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
            const t = unit([b[0] - a[0], b[1] - a[1]]);
            return [t[1], -t[0]];
        });
    }
    const offset = (pts, ns, d) => pts.map((p, i) => [p[0] + ns[i][0] * d, p[1] + ns[i][1] * d]);
    const lengths = pts => pts.reduce((a, p, i) => (a.push(i ? a[i - 1] + Math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]) : 0), a), []);

    /* ==========================================================================
       anatomy: labelled organ-system diagrams. Each base is one drawing with named
       parts and label anchors; the tool picks which labels to show, highlights
       parts, renames labels and switches to numbered or blank labels.
       ========================================================================== */
    const BASES = {};

    BASES.human_respiratory_system = {
        title: 'Human respiratory system (front view; left lung shown in section)',
        subjects: ['Biology'],
        W: 680, H: 500,
        cols: { left: 152, right: 528, top: 12, bottom: 440, bottomY: 482 },
        parts: {
            epiglottis: ['Epiglottis', 'right'], larynx: ['Larynx', 'right'], trachea: ['Trachea', 'right'],
            bronchus: ['Bronchus', 'left'], bronchiole: ['Bronchiole', 'right'], alveoli: ['Alveoli', 'right'],
            lung: ['Lung', 'left'], pleural_membranes: ['Pleural membranes', 'right'], pleural_fluid: ['Pleural fluid', 'right'],
            heart: ['Heart', 'left'], diaphragm: ['Diaphragm', 'bottom'], ribs: ['Cut end of rib', 'left']
        },
        default_labels: ['epiglottis', 'larynx', 'trachea', 'bronchus', 'ribs', 'lung', 'heart', 'diaphragm', 'pleural_membranes', 'alveoli', 'pleural_fluid', 'bronchiole'],
        draw(id) {
            const anchors = {};
            const RL = 'M296,118 C262,128 230,186 226,258 C222,320 216,378 222,422 C250,414 290,404 318,401 C322,360 306,318 312,262 C316,210 318,150 296,118 Z';
            const LL = 'M384,118 C418,128 450,186 454,258 C458,320 464,378 458,422 C430,414 396,404 374,402 C408,382 414,322 378,294 C364,272 362,212 364,184 C366,152 372,128 384,118 Z';
            let s = '';
            // chest wall and neck (context only)
            s += `<g style="fill:none;stroke:${C.leader}" stroke-width="1.6" filter="url(#${id}-wob)">
                <path d="M306,6 C306,58 298,84 262,100 C222,118 194,152 190,206 L186,488"/><path d="M374,6 C374,58 382,84 418,100 C458,118 486,152 490,206 L494,488"/></g>`;
            // diaphragm: a dome of muscle under both lungs
            const dia = 'M186,452 C250,392 430,392 494,452';
            s += `<g data-figpart="${id}:diaphragm">${tube(dia, C.bone, 11)}</g>`;
            anchors.diaphragm = [[340, 408]];
            // ribs cut in section: a chain of small ovals down each side of the chest
            const ribs = [];
            const chain = (p0, p1, p2) => {
                let g = '';
                for (let k = 0; k < 13; k++) {
                    const t = 0.03 + k * 0.074, c = qbez(p0, p1, p2, t), a = ang(qtan(p0, p1, p2, t));
                    ribs.push(c);
                    g += `<ellipse cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" rx="9" ry="5.4" transform="rotate(${num(a, 1)} ${num(c[0], 1)} ${num(c[1], 1)})" style="fill:${C.bone};stroke:${C.line}" stroke-width="1.2"/>`;
                }
                return g;
            };
            s += `<g data-figpart="${id}:ribs">${chain([248, 136], [196, 214], [204, 444])}${chain([432, 136], [484, 214], [476, 444])}</g>`;
            const leftRibs = ribs.slice(0, 13);
            anchors.ribs = [nearest(leftRibs, [206, 296]), nearest(leftRibs, [206, 334])];
            // right lung (viewer's left): whole
            s += `<g data-figpart="${id}:lung"><path d="${RL}" filter="url(#${id}-wob)" style="fill:${C.tissue};stroke:${C.line}" stroke-width="1.8"/></g>`;
            anchors.lung = [[262, 322]];
            // left lung (viewer's right) in section: parietal membrane | pleural fluid | visceral membrane | lung tissue
            s += `<g data-figpart="${id}:pleural_membranes"><path d="${LL}" style="fill:none;stroke:${C.membrane}" stroke-width="19" stroke-linejoin="round"/></g>
                <g data-figpart="${id}:pleural_fluid"><path d="${LL}" style="fill:none;stroke:${C.pfluid}" stroke-width="12" stroke-linejoin="round"/></g>
                <path d="${LL}" style="fill:${C.tissue2};stroke:none"/>
                <path d="${LL}" style="fill:none;stroke:${C.membrane}" stroke-width="3.6" stroke-linejoin="round"/>`;
            anchors.pleural_membranes = [[463.6, 296], [456.2, 312]];
            anchors.pleural_fluid = [[460.6 + 3.8, 364]];
            // bronchial tree inside the section: bronchi → bronchioles → clusters of alveoli (clipped to the lung)
            const segs = [], tips = [], mids = [];
            const grow = (p, a, len, w, depth) => {
                const q = [p[0] + len * Math.cos(rad(a)), p[1] + len * Math.sin(rad(a))];
                segs.push([p, q, w]);
                if (depth === 0) { tips.push([q, a]); return; }
                mids.push([(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]);
                grow(q, a - 27, len * 0.72, w * 0.7, depth - 1);
                grow(q, a + 25, len * 0.7, w * 0.7, depth - 1);
            };
            const root0 = [378, 236];
            [[-86, 44], [-40, 30], [8, 32], [46, 40], [78, 50]].forEach(([a, l]) => grow(root0, a, l, 5.4, 3));
            let tree = segs.map(([p, q, w]) => `<line x1="${num(p[0], 1)}" y1="${num(p[1], 1)}" x2="${num(q[0], 1)}" y2="${num(q[1], 1)}" style="stroke:${C.line}" stroke-width="${num(w + 1.8, 1)}" stroke-linecap="round"/>`).join('')
                + segs.map(([p, q, w]) => `<line x1="${num(p[0], 1)}" y1="${num(p[1], 1)}" x2="${num(q[0], 1)}" y2="${num(q[1], 1)}" style="stroke:${C.bone}" stroke-width="${num(w, 1)}" stroke-linecap="round"/>`).join('');
            let alv = '';
            tips.forEach(([q, a]) => {
                [a - 55, a, a + 55].forEach(b => {
                    const c = [q[0] + 4.6 * Math.cos(rad(b)), q[1] + 4.6 * Math.sin(rad(b))];
                    alv += `<circle cx="${num(c[0], 1)}" cy="${num(c[1], 1)}" r="3.6" style="fill:${C.tissue};stroke:${C.line}" stroke-width="0.9"/>`;
                });
            });
            s += `<clipPath id="${id}-ll"><path d="${LL}"/></clipPath>
                <g clip-path="url(#${id}-ll)"><g data-figpart="${id}:bronchiole">${tree}</g><g data-figpart="${id}:alveoli">${alv}</g></g>`;
            anchors.alveoli = [nearest(tips.map(t => t[0]), [436, 318])];
            anchors.bronchiole = [nearest(mids, [418, 372])];
            // airway: epiglottis, larynx (voice box), trachea with cartilage rings, two primary bronchi
            s += `<g data-figpart="${id}:bronchus">${tube('M334,204 C326,216 316,226 304,240', C.tissue2, 10)}${tube('M346,204 C356,214 368,224 380,236', C.tissue2, 10)}
                <path d="M334,204 C326,216 316,226 304,240 M346,204 C356,214 368,224 380,236" style="fill:none;stroke:${C.bone}" stroke-width="10" stroke-dasharray="3 3.5"/></g>`;
            anchors.bronchus = [[319, 223]];
            let rings = '';
            for (let y = 67; y <= 199; y += 8) rings += `<rect x="328" y="${y}" width="24" height="4.6" rx="2.2" style="fill:${C.bone};stroke:${C.line}" stroke-width="0.8"/>`;
            s += `<g data-figpart="${id}:trachea"><rect x="331" y="62" width="18" height="146" style="fill:${C.tissue2};stroke:${C.line}" stroke-width="1.3"/>${rings}</g>`;
            anchors.trachea = [[351, 132]];
            s += `<g data-figpart="${id}:larynx"><path d="M322,40 C322,33 358,33 358,40 L355,64 C350,68 330,68 325,64 Z" style="fill:${C.bone};stroke:${C.line}" stroke-width="1.6"/>
                <path d="M333,44 L340,53 L347,44" style="fill:none;stroke:${C.line}" stroke-width="1.2"/></g>`;
            anchors.larynx = [[357, 52]];
            s += `<g data-figpart="${id}:epiglottis"><path d="M331,37 C325,23 333,10 344,12 C351,14 348,25 342,31 C339,34 335,36 331,37 Z" style="fill:${C.bone};stroke:${C.line}" stroke-width="1.4"/></g>`;
            anchors.epiglottis = [[343, 16]];
            // heart between the lungs, resting on the diaphragm
            s += `<g data-figpart="${id}:heart"><path d="M308,286 C282,292 280,342 298,370 C314,394 338,404 368,398 C382,372 388,322 366,296 C352,282 326,280 308,286 Z" filter="url(#${id}-wob)" style="fill:${C.oxy};stroke:${C.line}" stroke-width="1.8"/>
                <path d="M326,290 C336,318 344,352 364,394" style="fill:none;stroke:${C.line}" stroke-width="1.1" opacity="0.55"/></g>`;
            anchors.heart = [[310, 346]];
            return { svg: s, anchors };
        }
    };

    const baseDesc = () => 'the drawing: ' + Object.entries(BASES).map(([k, b]) => `${k} (${b.title}; parts: ${Object.keys(b.parts).join(', ')}${(b.extras || []).length ? `; extras: ${b.extras.join(', ')}` : ''})`).join('; ');
    F.register('anatomy', {
        title: 'Labelled anatomy diagram (organ systems)',
        use_when: 'Any "draw a labelled diagram of …" organ system. Pick the base drawing, which parts to label, and optionally highlight parts or number the labels for an identify-the-part question.',
        subjects: ['Biology'],
        params: {
            base: { type: 'string', required: true, enum: Object.keys(BASES), desc: baseDesc() },
            labels: { type: 'array', desc: 'part ids to label, default the textbook set; [] for no labels' },
            highlight: { type: 'array', desc: 'part ids to emphasise (bold amber label and a ring on the part)' },
            rename: { type: 'object', desc: 'label text per part id, e.g. {"ribs": "Ribs"}; "\\n" breaks a line' },
            extras: { type: 'array', desc: 'optional parts a base can add to its drawing (listed per base as "extras")' },
            label_mode: { type: 'string', enum: LABEL_MODES, desc: '"text" (default), "numbers" (identify-the-part question) or "blank" (boxes to fill in)' }
        },
        parts: 'the base drawing\'s part ids',
        example: { base: 'human_respiratory_system' },
        validate(p) {
            const errs = checkParams(this.params, p);
            const b = BASES[p.base];
            if (!b) return errs.length ? errs : [`base must be one of ${Object.keys(BASES).join(', ')}`];
            ['labels', 'highlight'].forEach(k => (p[k] || []).forEach(x => { if (!b.parts[x]) errs.push(`${k}: "${x}" is not a part of ${p.base} (parts: ${Object.keys(b.parts).join(', ')})`); }));
            Object.keys(p.rename || {}).forEach(x => { if (!b.parts[x]) errs.push(`rename: "${x}" is not a part of ${p.base}`); });
            (p.extras || []).forEach(x => { if (!(b.extras || []).includes(x)) errs.push(`extras: "${x}" is not an extra of ${p.base} (extras: ${(b.extras || []).join(', ') || 'none'})`); });
            return errs;
        },
        render(p, id, label) {
            const b = BASES[p.base], d = b.draw(id, { extras: new Set(p.extras || []) });
            const want = p.labels || b.default_labels;
            // a part that is not drawn (an extra left out) has no anchor, so it gets no label
            const items = want.filter(k => d.anchors[k] && d.anchors[k].length)
                .map(k => ({ part: k, text: (p.rename && p.rename[k]) || b.parts[k][0], side: b.parts[k][1], at: d.anchors[k], ly: (b.label_y || {})[k], lx: (b.label_x || {})[k] }));
            const L = leaders(items, Object.assign({ id, mode: p.label_mode, highlight: p.highlight }, b.cols));
            return figure(id, b.W, b.H, d.svg + L.svg, label || b.title, L.key);
        }
    });

    /* ==========================================================================
       breathing_mechanism: side view of the thorax. Inspiration: diaphragm
       contracts and flattens, ribs and sternum move up and out, thoracic volume
       rises, air flows in. Expiration: the reverse. The two states come from the
       same geometry, so the volume change is always in the right direction.
       ========================================================================== */
    const BREATH = {
        inspiration: { F: [34, 262], C1: [96, 40], C2: [34, 150], D1: [86, 318], D2: [176, 330], B: [232, 352],
            texts: { air: 'Air entering lungs', ribs: 'Ribs and\nsternum\nraised', volume: 'Volume of\nthorax\nincreased', diaphragm: 'Diaphragm\ncontracted', ribcage: 'Rib cage' },
            caption: '(a) Inspiration' },
        expiration: { F: [60, 282], C1: [108, 52], C2: [60, 170], D1: [84, 222], D2: [190, 206], B: [232, 326],
            texts: { air: 'Air expelled from lungs', ribs: 'Ribs and\nsternum\nreturned to\noriginal\nposition', volume: 'Volume of\nthorax\ndecreased', diaphragm: 'Diaphragm\nrelaxed and\narched\nupwards', ribcage: 'Rib cage' },
            caption: '(b) Expiration' }
    };
    function breathPanel(id, phase, px, o) {
        const g = BREATH[phase], ins = phase === 'inspiration';
        const ox = px + 112, oy = 74, A = q => [ox + q[0], oy + q[1]];
        const TF = [150, 28], TB = [168, 28], B = g.B;
        const front = t => bez(TF, g.C1, g.C2, g.F, t), frontN = t => { const d = unit(bezTan(TF, g.C1, g.C2, g.F, t)); return [-d[1], d[0]]; };   // outward: away from the lung
        const dia = t => bez(g.F, g.D1, g.D2, B, t);
        const cavity = `M${pt(A(TF))} C${pt(A(g.C1))} ${pt(A(g.C2))} ${pt(A(g.F))} C${pt(A(g.D1))} ${pt(A(g.D2))} ${pt(A(B))} C${pt(A([240, 250]))} ${pt(A([204, 64]))} ${pt(A(TB))} Z`;
        let s = '';
        // spine (vertebrae with spinous processes) behind the thorax
        let spine = '';
        for (let i = 0; i < 15; i++) {
            const x = 244 + 7 * Math.sin(i / 14 * Math.PI), y = 22 + i * 25;
            spine += `<path d="M${pt(A([x, y]))} h24 q3,0 3,3 v14 q0,3 -3,3 h-24 q-3,0 -3,-3 v-14 q0,-3 3,-3 Z" style="fill:${C.bone};stroke:${C.line}" stroke-width="1.1"/>
                <path d="M${pt(A([x + 26, y + 5]))} l14,8 l-2,6 l-12,-4 Z" style="fill:${C.bone};stroke:${C.line}" stroke-width="1"/>`;
        }
        s += `<g data-figpart="${id}:spine">${spine}</g>`;
        // the diaphragm's crus: its muscle anchors down along the spine
        const crus = `M${pt(A(B))} C${pt(A([238, B[1] + 34]))} ${pt(A([242, 392]))} ${pt(A([240, 424]))}`;
        s += `<g data-figpart="${id}:diaphragm"><path d="${crus}" style="fill:none;stroke:${C.line}" stroke-width="7.5" stroke-linecap="round"/><path d="${crus}" style="fill:none;stroke:${C.muscle}" stroke-width="4.5" stroke-linecap="round"/></g>`;
        // pleura (pink) around the lung (red), inside the thoracic wall
        s += `<g data-figpart="${id}:thorax"><path d="${cavity}" style="fill:none;stroke:${C.tissue}" stroke-width="18" stroke-linejoin="round"/>
            <path d="${cavity}" filter="url(#${id}-wob)" style="fill:${C.oxy};stroke:${C.line}" stroke-width="1.4"/></g>`;
        const dpath = `M${pt(A(g.F))} C${pt(A(g.D1))} ${pt(A(g.D2))} ${pt(A(B))}`;
        // muscle band with striations across it
        let stri = '';
        for (let k = 1; k < 18; k++) {
            const t = k / 18, q = A(dia(t)), d = unit(bezTan(g.F, g.D1, g.D2, B, t));
            stri += `<line x1="${num(q[0] - d[1] * 4, 1)}" y1="${num(q[1] + d[0] * 4, 1)}" x2="${num(q[0] + d[1] * 4, 1)}" y2="${num(q[1] - d[0] * 4, 1)}" style="stroke:${C.line}" stroke-width="0.8" opacity="0.7"/>`;
        }
        s += `<g data-figpart="${id}:diaphragm"><path d="${dpath}" style="fill:none;stroke:${C.line}" stroke-width="11" stroke-linecap="round"/><path d="${dpath}" style="fill:none;stroke:${C.muscle}" stroke-width="8" stroke-linecap="round"/>${stri}</g>`;
        // trachea
        s += `<g data-figpart="${id}:air"><path d="M${pt(A([150, 30]))} L${pt(A([150, -6]))} L${pt(A([168, -6]))} L${pt(A([168, 30]))}" style="fill:${C.oxy};stroke:${C.line}" stroke-width="1.4"/></g>`;
        // rib cage + sternum: ovals just outside the front wall
        const ribPts = [];
        let ribs = '';
        for (let k = 0; k < 12; k++) {
            const t = 0.1 + k * 0.08, c0 = front(t), n = frontN(t), c = [c0[0] + n[0] * 17, c0[1] + n[1] * 17], a = ang(bezTan(TF, g.C1, g.C2, g.F, t));
            ribPts.push({ t, c: A(c), n });
            ribs += `<ellipse cx="${num(A(c)[0], 1)}" cy="${num(A(c)[1], 1)}" rx="8.6" ry="5.2" transform="rotate(${num(a, 1)} ${num(A(c)[0], 1)} ${num(A(c)[1], 1)})" style="fill:${C.membrane};stroke:${C.line}" stroke-width="1.1"/>`;
        }
        s += `<g data-figpart="${id}:ribcage"><g data-figpart="${id}:ribs">${ribs}</g></g>`;
        // movement arrows
        let arr = '';
        const air = ins ? [A([159, -38]), A([159, -8])] : [A([159, -8]), A([159, -38])];
        arr += `<g data-figpart="${id}:air">${arrow(id, air[0], air[1], 'ink', 2.2)}</g>`;
        const flows = [[[152, 70], [120, 138]], [[168, 84], [166, 160]], [[186, 92], [206, 150]]];
        arr += flows.map(([a, b]) => ins ? arrow(id, A(a), A(b), 'ink', 1.6) : arrow(id, A(b), A(a), 'ink', 1.6)).join('');
        [0.34, 0.5, 0.66].forEach(t => {
            const r = ribPts.reduce((x, y) => Math.abs(y.t - t) < Math.abs(x.t - t) ? y : x), n = r.n;
            const near = [r.c[0] + n[0] * 12, r.c[1] + n[1] * 12], far = [r.c[0] + n[0] * 34, r.c[1] + n[1] * 34 - (ins ? 12 : 0)];
            arr += `<g data-figpart="${id}:ribs">${ins ? arrow(id, near, far, 'ink', 1.6) : arrow(id, far, near, 'ink', 1.6)}</g>`;
        });
        [0.3, 0.45, 0.6].forEach(t => {
            const q = A(dia(t)), a = [q[0], q[1] + 16], b = [q[0], q[1] + 40];
            arr += `<g data-figpart="${id}:diaphragm">${ins ? arrow(id, a, b, 'ink', 1.6) : arrow(id, b, a, 'ink', 1.6)}</g>`;
        });
        s += arr;
        const items = [
            { part: 'air', text: g.texts.air, side: 'top', at: [A([159, -41])] },
            { part: 'ribs', text: g.texts.ribs, side: 'left', at: [ribPts[4].c] },
            { part: 'ribcage', text: g.texts.ribcage, side: 'left', at: [ribPts[9].c] },
            { part: 'diaphragm', text: g.texts.diaphragm, side: 'left', at: [A(dia(0.2))], ly: A(dia(0.2))[1] + 46 },
            { part: 'thorax', text: g.texts.volume, side: 'right', at: [A([176, 196])], ly: oy + 150 }
        ];
        const L = leaders(items.filter(i => o.labels.includes(i.part)), { id, mode: o.mode, highlight: o.highlight, left: px + 106, right: px + 408, top: 60, bottom: 500, topY: 26, size: 16 });
        s += L.svg + (o.caption ? tx(px + 240, 528, g.caption, { size: 19, anchor: 'middle', weight: 700 }) : '');
        return { svg: s, key: L.key };
    }
    F.register('breathing_mechanism', {
        title: 'Mechanism of breathing (inspiration / expiration, side view)',
        use_when: 'How breathing works: diaphragm, intercostal muscles, ribs and sternum, thoracic volume and air flow, in inspiration, expiration or both side by side.',
        subjects: ['Biology'],
        params: {
            phase: { type: 'string', required: true, enum: ['inspiration', 'expiration', 'both'], desc: 'which state to draw' },
            labels: { type: 'array', items: { enum: ['air', 'ribs', 'ribcage', 'diaphragm', 'thorax'] }, desc: 'default all five' },
            highlight: { type: 'array', items: { enum: ['air', 'ribs', 'ribcage', 'diaphragm', 'thorax'] } },
            label_mode: { type: 'string', enum: LABEL_MODES }
        },
        parts: 'air, ribs, ribcage, diaphragm, thorax, spine',
        example: { phase: 'both' },
        validate(p) { return checkParams(this.params, p); },
        render(p, id, label) {
            const o = { labels: p.labels || ['air', 'ribs', 'ribcage', 'diaphragm', 'thorax'], mode: p.label_mode, highlight: p.highlight, caption: p.phase === 'both' };
            const phases = p.phase === 'both' ? ['inspiration', 'expiration'] : [p.phase];
            const panels = phases.map((ph, i) => breathPanel(id, ph, i * 480, o));
            // numbered labels keep counting across the two panels
            let n = 0;
            const key = [];
            const svgs = panels.map(pn => {
                const base = n;
                pn.key.forEach(k => key.push(Object.assign({}, k, { n: k.n + base })));
                n += pn.key.length;
                return base && p.label_mode === 'numbers' ? pn.svg.replace(/(font-family="Inter, system-ui, sans-serif"[^>]*>)(\d+)</g, (m, a, d) => `${a}${+d + base}<`) : pn.svg;
            });
            return figure(id, 480 * phases.length, p.phase === 'both' ? 540 : 510, svgs.join(''), label, key);
        }
    });

    /* ==========================================================================
       gas_exchange_circuit: inspired air → alveolus → pulmonary vein → heart →
       systemic arteries → body tissues → systemic veins → heart → pulmonary
       artery → alveolus, with partial pressures. Code checks the gradients, so a
       figure can never show O₂ or CO₂ diffusing the wrong way.
       ========================================================================== */
    const GASES = ['alveolar', 'arterial', 'venous'];
    F.register('gas_exchange_circuit', {
        title: 'Exchange of gases at the alveolus and the tissues, with transport in blood',
        use_when: 'Partial pressures and diffusion of O₂ / CO₂ between alveolar air, blood and tissues; pulmonary and systemic circulation of oxygenated and deoxygenated blood.',
        subjects: ['Biology'],
        params: {
            alveolar: { type: 'object', desc: '{pO2, pCO2} in mm Hg (default 104, 40)' },
            arterial: { type: 'object', desc: 'oxygenated blood {pO2, pCO2} (default 95, 40)' },
            venous: { type: 'object', desc: 'deoxygenated blood {pO2, pCO2} (default 40, 45)' },
            show_values: { type: 'boolean', desc: 'default true' },
            show_chambers: { type: 'boolean', desc: 'RA / RV / LA / LV in the heart (default true)' },
            labels: { type: 'boolean', desc: 'default true' },
            highlight: { type: 'array', items: { enum: ['alveolus', 'pulmonary_artery', 'pulmonary_vein', 'heart', 'systemic_arteries', 'systemic_veins', 'tissues'] } },
            label_mode: { type: 'string', enum: LABEL_MODES }
        },
        parts: 'air, alveolus, pulmonary_artery, pulmonary_vein, heart, systemic_arteries, systemic_veins, tissues',
        example: {},
        values(p) {
            const d = { alveolar: { pO2: 104, pCO2: 40 }, arterial: { pO2: 95, pCO2: 40 }, venous: { pO2: 40, pCO2: 45 } };
            GASES.forEach(k => { d[k] = Object.assign({}, d[k], p[k] || {}); });
            return d;
        },
        validate(p) {
            const errs = checkParams(this.params, p);
            const v = this.values(p);
            GASES.forEach(k => ['pO2', 'pCO2'].forEach(g => { const x = v[k][g]; if (typeof x !== 'number' || !(x >= 0 && x <= 800)) errs.push(`${k}.${g} must be a number of mm Hg (0–800)`); }));
            if (errs.length) return errs;
            // diffusion always runs from high to low partial pressure
            if (!(v.venous.pO2 < v.alveolar.pO2)) errs.push('venous pO2 must be lower than alveolar pO2 (O2 diffuses from the alveolus into the blood)');
            if (!(v.arterial.pO2 > v.venous.pO2)) errs.push('arterial pO2 must be higher than venous pO2 (the tissues take up O2)');
            if (!(v.arterial.pO2 <= v.alveolar.pO2)) errs.push('arterial pO2 cannot exceed alveolar pO2');
            if (!(v.venous.pCO2 > v.alveolar.pCO2)) errs.push('venous pCO2 must be higher than alveolar pCO2 (CO2 diffuses out into the alveolus)');
            if (!(v.venous.pCO2 > v.arterial.pCO2)) errs.push('venous pCO2 must be higher than arterial pCO2 (the tissues add CO2)');
            return errs;
        },
        render(p, id, label) {
            const v = this.values(p), vals = p.show_values !== false, hl = new Set(p.highlight || []);
            const glow = part => hl.has(part) ? ` style="filter:drop-shadow(0 0 3px ${C.hl})"` : '';
            const V = (k, g) => `p${g === 'pO2' ? 'O_2' : 'CO_2'} = ${num(v[k][g])} mm Hg`;
            let s = '';
            // alveolus with its neck; inspired and expired air
            s += `<g data-figpart="${id}:alveolus"${glow('alveolus')}><path d="M326,40 L326,64 A56,56 0 1,0 354,64 L354,40" filter="url(#${id}-wob)" style="fill:${C.fluid};stroke:${C.line}" stroke-width="2"/>
                <path d="M326,40 C326,34 320,32 313,31 M354,40 C354,34 360,32 367,31" style="fill:none;stroke:${C.line}" stroke-width="2"/>
                ${tx(340, 95, 'Alveolar air', { size: 16, anchor: 'middle' })}${vals ? tx(340, 117, V('alveolar', 'pO2').replace(' = ', '='), { size: 14, anchor: 'middle' }) + tx(340, 140, V('alveolar', 'pCO2').replace(' = ', '='), { size: 14, anchor: 'middle' }) : ''}</g>`;
            s += `<g data-figpart="${id}:air">${carrow(id, 'M288,18 Q326,14 333,46', 'ink', 1.8)}${carrow(id, 'M347,46 Q354,14 392,18', 'ink', 1.8)}
                ${tx(284, 24, 'Inspired air', { size: 16, anchor: 'end' })}${tx(396, 24, 'Expired air', { size: 16, anchor: 'start' })}</g>`;
            // pulmonary circulation
            const PA = 'M316,262 C312,232 262,238 262,206 C262,182 296,180 340,180', PV = 'M340,180 C384,180 418,182 418,208 C418,236 372,236 366,262';
            s += `<g data-figpart="${id}:pulmonary_artery"${glow('pulmonary_artery')}>${tube(PA, C.deoxy, 11)}${arrow(id, [286, 232], [286, 206], 'pencil', 1.6)}</g>`;
            s += `<g data-figpart="${id}:pulmonary_vein"${glow('pulmonary_vein')}>${tube(PV, C.oxy, 11)}${arrow(id, [394, 206], [394, 232], 'pencil', 1.6)}</g>`;
            // diffusion at the alveolus: CO2 out of the blood, O2 in
            s += `${arrow(id, [331, 182], [331, 158], 'v', 1.8)}${arrow(id, [349, 156], [349, 180], 'a', 1.8)}
                ${tx(322, 168, 'CO_2', { size: 14, anchor: 'end', color: COL.v })}${tx(358, 168, 'O_2', { size: 14, anchor: 'start', color: COL.a })}`;
            // systemic circulation: arteries leave the left ventricle, veins return to the right atrium
            const SA = 'M390,330 L558,330 Q590,330 590,362 L590,470 Q590,500 558,500 L340,500', SV = 'M340,500 L122,500 Q90,500 90,470 L90,308 Q90,276 122,276 L290,276';
            s += `<g data-figpart="${id}:systemic_arteries"${glow('systemic_arteries')}>${tube(SA, C.oxy, 11)}${arrow(id, [610, 386], [610, 430], 'pencil', 1.8)}</g>`;
            s += `<g data-figpart="${id}:systemic_veins"${glow('systemic_veins')}>${tube(SV, C.deoxy, 11)}${arrow(id, [70, 430], [70, 386], 'pencil', 1.8)}</g>`;
            // heart: right side (deoxygenated) on the viewer's left, as in every textbook diagram
            const HEART = 'M290,272 C290,258 304,252 318,254 L362,254 C376,252 390,258 390,272 L390,330 C390,356 366,378 340,390 C314,378 290,356 290,330 Z';
            s += `<g data-figpart="${id}:heart"${glow('heart')}><clipPath id="${id}-hl"><rect x="280" y="240" width="60" height="160"/></clipPath><clipPath id="${id}-hr"><rect x="340" y="240" width="60" height="160"/></clipPath>
                <path d="${HEART}" clip-path="url(#${id}-hl)" style="fill:${C.deoxy}"/><path d="${HEART}" clip-path="url(#${id}-hr)" style="fill:${C.oxy}"/>
                <path d="${HEART}" filter="url(#${id}-wob)" style="fill:none;stroke:${C.line}" stroke-width="2"/>
                <line x1="340" y1="254" x2="340" y2="388" style="stroke:${C.line}" stroke-width="1.6"/><line x1="292" y1="296" x2="388" y2="296" style="stroke:${C.line}" stroke-width="1.2" stroke-dasharray="4 3"/>
                ${p.show_chambers !== false ? ['RA', 315, 282, 'RV', 316, 334, 'LA', 365, 282, 'LV', 364, 334].reduce((a, x, i, arr) => i % 3 ? a : a + tx(arr[i + 1], arr[i + 2], x, { size: 15, anchor: 'middle', color: C.paper, weight: 700 }), '') : ''}</g>`;
            // body tissues: exchange with the systemic capillaries
            let cells = '';
            [[304, 526], [340, 532], [376, 526]].forEach(([x, y]) => { cells += `<ellipse cx="${x}" cy="${y}" rx="25" ry="19" filter="url(#${id}-wob)" style="fill:${C.tissue};stroke:${C.line}" stroke-width="1.5"/><ellipse cx="${x}" cy="${y + 2}" rx="6" ry="4.6" style="fill:${C.nucleus}"/>`; });
            s += `<g data-figpart="${id}:tissues"${glow('tissues')}>${cells}</g>
                ${arrow(id, [351, 496], [351, 516], 'a', 1.8)}${arrow(id, [329, 516], [329, 496], 'v', 1.8)}
                ${tx(358, 486, 'O_2', { size: 14, color: COL.a })}${tx(322, 486, 'CO_2', { size: 14, anchor: 'end', color: COL.v })}`;
            // blood values beside the systemic vessels (inside the loop)
            if (vals) {
                s += tx(108, 402, V('venous', 'pO2'), { size: 15 }) + tx(108, 426, V('venous', 'pCO2'), { size: 15 });
                s += tx(572, 402, V('arterial', 'pO2'), { size: 15, anchor: 'end' }) + tx(572, 426, V('arterial', 'pCO2'), { size: 15, anchor: 'end' });
            }
            let key = [];
            if (p.labels !== false) {
                const items = [
                    { part: 'alveolus', text: 'Alveolus', side: 'right', at: [[396, 112]] },
                    { part: 'pulmonary_artery', text: 'Pulmonary\nartery', side: 'left', at: [[262, 212]] },
                    { part: 'pulmonary_vein', text: 'Pulmonary\nvein', side: 'right', at: [[418, 212]], ly: 214 },
                ];
                const L = leaders(items, { id, mode: p.label_mode, highlight: p.highlight, left: 222, right: 462, top: 20, bottom: 250, size: 16 });
                s += L.svg; key = L.key;
                // loop and tissue names sit next to their vessels (no leaders needed)
                const extra = [['systemic_veins', 'Systemic veins\n(deoxygenated blood)', 108, 352, 'start'], ['systemic_arteries', 'Systemic arteries\n(oxygenated blood)', 572, 352, 'end'], ['tissues', 'Body tissues', 340, 574, 'middle']];
                extra.forEach(([part, text, x, y, anchor]) => {
                    const n = key.length + 1, on = hl.has(part);
                    key.push({ n, part, text: text.replace(/\n/g, ' ') });
                    if (p.label_mode === 'numbers') s += `<g data-figpart="${id}:${part}"><circle cx="${anchor === 'end' ? x - 12 : anchor === 'start' ? x + 12 : x}" cy="${y - 6}" r="11.5" style="fill:${C.paper};stroke:${C.label}" stroke-width="1.6"/><text x="${anchor === 'end' ? x - 12 : anchor === 'start' ? x + 12 : x}" y="${y}" font-size="16" font-weight="700" text-anchor="middle" font-family="Inter, system-ui, sans-serif" style="fill:${C.label}">${n}</text></g>`;
                    else if (p.label_mode === 'blank') s += `<rect x="${anchor === 'end' ? x - 110 : anchor === 'start' ? x : x - 55}" y="${y - 17}" width="110" height="22" rx="3" style="fill:${C.paper};stroke:${C.label}" stroke-width="1.3" stroke-dasharray="4 3"/>`;
                    else s += `<g data-figpart="${id}:${part}">${tx(x, y, text, { size: 16, anchor, color: on ? C.hl : C.label, weight: on ? 700 : null })}</g>`;
                });
            }
            return figure(id, 680, 590, s, label, key);
        }
    });

    /* ==========================================================================
       layered_section: a wall cut in section, drawn as bands offset from one
       smooth curve, so the layers always stay parallel and in order. Shapes:
       "sac" (an alveolus / Bowman's capsule-like pouch with an opening at the top)
       and "flat" (a sheet: membranes, a leaf or skin layer). An optional blood
       vessel runs along part of the wall, with red blood cells.
       ========================================================================== */
    const LAYER_KINDS = ['cells', 'thin_cells', 'membrane'];
    F.register('layered_section', {
        title: 'Wall in section with its layers (alveolus and capillary, membranes)',
        use_when: 'The layers something must cross or that make up a wall: the diffusion membrane of the alveolus (squamous epithelium, basement substance, capillary endothelium), a capillary with red blood cells, any layered sheet.',
        subjects: ['Biology'],
        params: {
            shape: { type: 'string', enum: ['sac', 'flat'], desc: '"sac" (default) or "flat"' },
            cavity: { type: 'string', desc: 'name inside the cavity, e.g. "Alveolar cavity"' },
            opening: { type: 'string', desc: 'label for what moves through the opening (sac only), e.g. "Air"' },
            layers: { type: 'array', required: true, desc: 'from the cavity outwards: {id, label, kind: cells|thin_cells|membrane, thickness (px 3–24), vessel_only (true if it belongs to the vessel wall)}' },
            vessel: { type: 'object', desc: '{label, cell_label, from, to}: a blood vessel along the wall from fraction `from` to `to` of its length (0–1), with red blood cells' },
            diffusion: { type: 'array', desc: '[{gas: "O_2", dir: "out"}]: "out" = from the cavity into the vessel, "in" = the reverse' },
            highlight: { type: 'array', desc: 'layer ids (or "vessel", "rbc", "cavity") to emphasise' },
            label_mode: { type: 'string', enum: LABEL_MODES }
        },
        parts: 'each layer id, vessel, rbc, cavity, opening',
        example: { shape: 'sac', cavity: 'Alveolar cavity', opening: 'Air', layers: [{ id: 'epithelium', label: 'Squamous epithelium', kind: 'cells', thickness: 14 }, { id: 'basement', label: 'Basement substance', kind: 'membrane', thickness: 5 }, { id: 'endothelium', label: 'Endothelium of blood capillary', kind: 'thin_cells', thickness: 6, vessel_only: true }], vessel: { label: 'Blood capillary', cell_label: 'Red blood cell', from: 0.2, to: 0.88 } },
        validate(p) {
            const errs = checkParams(this.params, p);
            const ls = p.layers || [];
            if (ls.length < 1 || ls.length > 6) errs.push('layers must have 1–6 layers');
            ls.forEach((l, i) => {
                if (!l || !l.id || !l.label) errs.push(`layers[${i}] needs id and label`);
                if (l && l.kind && !LAYER_KINDS.includes(l.kind)) errs.push(`layers[${i}].kind must be one of ${LAYER_KINDS.join(', ')}`);
                if (l && l.thickness != null && !(l.thickness >= 3 && l.thickness <= 24)) errs.push(`layers[${i}].thickness must be 3–24`);
            });
            if (ls.some(l => l && l.vessel_only) && !p.vessel) errs.push('a vessel_only layer needs a vessel');
            if (p.vessel) {
                const { from = 0.2, to = 0.9 } = p.vessel;
                if (!(from >= 0 && to <= 1 && to - from >= 0.15)) errs.push('vessel.from/to must be fractions 0–1 with to − from ≥ 0.15');
                // the sac's neck bends too tightly for a vessel to follow it
                if ((p.shape || 'sac') === 'sac' && (from < 0.1 || to > 0.9)) errs.push('in a sac the vessel must stay between 0.1 and 0.9 of the wall (the neck is too sharp a bend)');
            }
            (p.diffusion || []).forEach((d, i) => { if (!d || !d.gas || !['in', 'out'].includes(d.dir)) errs.push(`diffusion[${i}] needs gas and dir "in" | "out"`); });
            return errs;
        },
        render(p, id, label) {
            const sac = (p.shape || 'sac') === 'sac';
            const W = 720, H = sac ? 450 : 330, hl = new Set(p.highlight || []), CX = 380;   // CX: centre of the sac
            const ctrl = sac
                ? [[346, 58], [348, 116], [380, 152], [410, 206], [418, 258], [400, 314], [354, 354], [300, 366], [246, 354], [202, 314], [184, 258], [192, 204], [220, 156], [252, 118], [254, 58]].map(q => [q[0] + CX - 300, q[1]])
                : [[500, 130], [140, 130]];
            const cl = sac ? spline(ctrl, 14) : Array.from({ length: 60 }, (_, i) => [500 - i * 360 / 59, 130]);
            const ns = normals(cl), len = lengths(cl), total = len[len.length - 1];
            const idx = f => { const L = f * total; let i = 0; while (i < len.length - 1 && len[i] < L) i++; return i; };
            const ves = p.vessel ? Object.assign({ from: 0.2, to: 0.9 }, p.vessel) : null;
            const vi = ves ? [idx(ves.from), idx(ves.to)] : null;
            let s = '';
            // cavity
            s += `<g data-figpart="${id}:cavity">` + (sac
                ? `<path d="${poly(cl)} Z" style="fill:${C.fluid};stroke:none"/>`
                : `<rect x="130" y="40" width="380" height="90" style="fill:${C.fluid}"/>`) + '</g>';
            // bands, cavity outwards
            const band = (d1, d2, i0, i1, fill, part, extra = '') => {
                const a = offset(cl, ns, d1).slice(i0, i1 + 1), b = offset(cl, ns, d2).slice(i0, i1 + 1).reverse();
                return `<g data-figpart="${id}:${esc(part)}"${hl.has(part) ? ` style="filter:drop-shadow(0 0 2.5px ${C.hl})"` : ''}><path d="${poly(a.concat(b))} Z" style="fill:${fill};stroke:${C.line}" stroke-width="1.1" stroke-linejoin="round"/>${extra}</g>`;
            };
            const anchorsOf = {};
            let d = 0;
            const all = [0, cl.length - 1];
            (p.layers || []).forEach(l => {
                const t = l.thickness || (l.kind === 'membrane' ? 5 : l.kind === 'thin_cells' ? 6 : 14);
                const [i0, i1] = l.vessel_only && vi ? vi : all;
                const fill = l.kind === 'membrane' ? C.basement : l.kind === 'thin_cells' ? C.tissue2 : C.cell;
                let extra = '';
                const mid = offset(cl, ns, d + t / 2);
                if (l.kind === 'cells') {           // cell boundaries across the layer and a flat nucleus in each cell
                    const inner = offset(cl, ns, d), outer = offset(cl, ns, d + t);
                    let last = -1e9, cellMid = [];
                    for (let i = i0; i <= i1; i++) {
                        if (len[i] - last >= 26) {
                            if (last > -1e9) cellMid.push(Math.round((i + idx(last / total)) / 2));
                            extra += `<line x1="${num(inner[i][0], 1)}" y1="${num(inner[i][1], 1)}" x2="${num(outer[i][0], 1)}" y2="${num(outer[i][1], 1)}" style="stroke:${C.line}" stroke-width="0.8"/>`;
                            last = len[i];
                        }
                    }
                    cellMid.forEach(i => { const a = ang([ns[i][1], -ns[i][0]]); extra += `<ellipse cx="${num(mid[i][0], 1)}" cy="${num(mid[i][1], 1)}" rx="5.4" ry="2.6" transform="rotate(${num(a, 1)} ${num(mid[i][0], 1)} ${num(mid[i][1], 1)})" style="fill:${C.nucleus}"/>`; });
                } else if (l.kind === 'thin_cells') {   // spindle-shaped nuclei spaced along the lining
                    for (let i = i0 + 6; i <= i1 - 3; i += 11) { const a = ang([ns[i][1], -ns[i][0]]); extra += `<ellipse cx="${num(mid[i][0], 1)}" cy="${num(mid[i][1], 1)}" rx="7" ry="1.8" transform="rotate(${num(a, 1)} ${num(mid[i][0], 1)} ${num(mid[i][1], 1)})" style="fill:${C.nucleus}"/>`; }
                }
                s += band(d, d + t, i0, i1, fill, l.id, extra);
                anchorsOf[l.id] = { d: d + t / 2, i0, i1 };
                d += t;
            });
            // blood vessel: lumen with red blood cells, then its outer wall
            let rbcPts = [];
            if (ves) {
                const lumen = 24, [i0, i1] = vi, c = offset(cl, ns, d + lumen / 2);
                let rb = '', last = -1e9;
                for (let i = i0 + 2; i <= i1 - 2; i++) {
                    if (len[i] - last >= 21) {
                        const a = ang([ns[i][1], -ns[i][0]]);
                        rb += `<ellipse cx="${num(c[i][0], 1)}" cy="${num(c[i][1], 1)}" rx="8.6" ry="7.4" transform="rotate(${num(a, 1)} ${num(c[i][0], 1)} ${num(c[i][1], 1)})" style="fill:${C.rbc};stroke:${C.line}" stroke-width="0.8"/><ellipse cx="${num(c[i][0], 1)}" cy="${num(c[i][1], 1)}" rx="3.6" ry="2.8" transform="rotate(${num(a, 1)} ${num(c[i][0], 1)} ${num(c[i][1], 1)})" style="fill:${C.rbc2}"/>`;
                        rbcPts.push(c[i]);
                        last = len[i];
                    }
                }
                s += band(d, d + lumen, i0, i1, C.plasma, 'vessel', `<g data-figpart="${id}:rbc">${rb}</g>`);
                anchorsOf.vessel = { d: d + lumen / 2, i0, i1 };
                s += band(d + lumen, d + lumen + 5, i0, i1, C.tissue2, 'vessel');
                // flow into the vessel at its start
                const st = offset(cl, ns, d + lumen / 2)[i0], tg = unit([cl[i0 + 1][0] - cl[i0][0], cl[i0 + 1][1] - cl[i0][1]]);
                s += arrow(id, [st[0] - tg[0] * 40, st[1] - tg[1] * 40], [st[0] - tg[0] * 8, st[1] - tg[1] * 8], 'pencil', 1.8);
            }
            // opening (sac): air moves both ways
            if (sac) s += `<g data-figpart="${id}:opening">${arrow(id, [CX - 10, 34], [CX - 10, 96], 'ink', 1.8)}${arrow(id, [CX + 10, 96], [CX + 10, 34], 'ink', 1.8)}</g>`;
            if (p.cavity) s += `<g data-figpart="${id}:cavity">${tx(sac ? CX : 320, sac ? 262 : 92, p.cavity, { size: 19, anchor: 'middle' })}</g>`;
            // diffusion across the wall
            (p.diffusion || []).forEach((g, k) => {
                const i = vi ? Math.round(vi[0] + (vi[1] - vi[0]) * (0.42 + k * 0.16)) : Math.round(cl.length * (0.45 + k * 0.1));
                const a = offset(cl, ns, -30)[i], b = offset(cl, ns, (anchorsOf.vessel ? anchorsOf.vessel.d : d) + 2)[i];
                const [from, to] = g.dir === 'out' ? [a, b] : [b, a];
                const col = /O_?2$/.test(g.gas) && !/CO/.test(g.gas) ? 'a' : 'v';
                s += arrow(id, from, to, col, 2) + tx(a[0] + (a[0] < CX ? 10 : -10), a[1] + (sac ? -6 : -8), g.gas, { size: 15, anchor: a[0] < CX ? 'start' : 'end', color: COL[col] });
            });
            // labels: each layer is pointed to where it lies on the left or right half
            const items = [], sideOf = pnt => pnt[0] < (sac ? CX : 9999) ? 'left' : 'right';
            const place = (part, text, frac) => {
                const a = anchorsOf[part];
                if (!a) return;
                const i = Math.round(a.i0 + (a.i1 - a.i0) * frac), q = offset(cl, ns, a.d)[i];
                items.push({ part, text, side: sideOf(q), at: [q] });
            };
            const fracs = sac ? [0.9, 0.06, 0.12, 0.2, 0.5] : [0.15, 0.35, 0.55, 0.75, 0.9];
            (p.layers || []).forEach((l, k) => place(l.id, l.label, l.at != null ? l.at : fracs[k % fracs.length]));
            if (ves && ves.label) place('vessel', ves.label, sac ? 0.78 : 0.3);
            if (ves && ves.cell_label && rbcPts.length) {
                const q = sac ? nearest(rbcPts, [CX + 92, 340]) : rbcPts[Math.floor(rbcPts.length * 0.6)];
                items.push({ part: 'rbc', text: ves.cell_label, side: sac ? 'right' : 'right', at: [q] });
            }
            if (sac && p.opening) items.push({ part: 'opening', text: p.opening, side: 'left', at: [[CX - 12, 60]], ly: 40 });
            if (!sac) items.forEach(i => { i.side = 'right'; });
            const L = leaders(items, { id, mode: p.label_mode, highlight: p.highlight, left: sac ? 196 : 168, right: sac ? 572 : 548, top: 18, bottom: H - 12, size: 16 });
            return figure(id, W, H, s + L.svg, label, L.key);
        }
    });

    /* answer key of a numbered figure: [{n, part, text}] (for "identify the part" questions) */
    // a panels figure carries one key per panel (tagged with its letter); numbering restarts in each panel
    function answerKey(tool, params, opts = {}) {
        const svgText = F.render(tool, Object.assign({}, params, { label_mode: 'numbers' }), opts);
        const unesc = t => t.replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
        const out = [];
        for (const m of svgText.matchAll(/<metadata data-answer-key="([^"]*)"(?: data-panel="([^"]*)")?/g)) {
            JSON.parse(unesc(m[1])).forEach(k => out.push(m[2] ? Object.assign({ panel: m[2] }, k) : k));
        }
        return out;
    }

    function addBase(name, def) {
        BASES[name] = def;
        const p = F.families.anatomy.params.base;
        if (!p.enum.includes(name)) p.enum.push(name);
        p.desc = baseDesc();
    }
    // drawing helpers for base packs in other files (figures-bio-diversity.js, …)
    const kit = { HAND_FONT, C, COL, tx, arrow, carrow, tube, leaders, figure, bez, bezTan, qbez, qtan, unit, ang, nearest, spline, normals, offset, lengths, rad, pt, poly };
    F.bio = { bases: BASES, addBase, leaders, answerKey, kit, LABEL_MODES };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
