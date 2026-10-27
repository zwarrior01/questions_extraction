/* Figure renderers for the solution player (SVG, no dependencies).

   QXSolFig.create(host, figure, computed) -> { setLayers(list), pulse() }
     figure    the spec's 'figure' block (type, states, labelled points ...)
     computed  the build's computed.figure block: every size and label here comes from the verified quantities,
               so the renderer never invents a number. Layers fade in or out with CSS when the state changes.

   Types
     compare_wires  two hanging wires, drawn to scale. Layers: base, L, r, A, F, dots, stress. Each part that
                    stands for a quantity carries data-q, so focus([names]) lights it up and a tap reports it.
     stress_strain  labelled-point graph. Layers: axes, curve, points, regions (or a point id). O to the
                    proportional limit is a straight line; after that a monotone cubic through the points, so the
                    curve never overshoots: the highest point drawn is the ultimate point, and it ends at fracture.
*/
(function () {
    const NS = 'http://www.w3.org/2000/svg';
    const el = (tag, attrs = {}, parent) => {
        const n = document.createElementNS(NS, tag);
        for (const [k, v] of Object.entries(attrs)) if (v !== undefined && v !== null) n.setAttribute(k, v);
        if (parent) parent.appendChild(n);
        return n;
    };
    const text = (parent, x, y, s, cls, anchor = 'middle') => {
        const t = el('text', { x, y, class: cls, 'text-anchor': anchor }, parent);
        t.textContent = s;
        return t;
    };

    // label TeX -> plain text for SVG (the checker only lets this small subset through)
    const GREEK = { sigma: 'σ', varepsilon: 'ε', epsilon: 'ε', Delta: 'Δ', pi: 'π', rho: 'ρ', theta: 'θ', alpha: 'α' };
    const SUB = { 0: '₀', 1: '₁', 2: '₂', 3: '₃', 4: '₄', 5: '₅', 6: '₆', 7: '₇', 8: '₈', 9: '₉' };
    const SUP = { 2: '²', 3: '³', '-': '⁻', 1: '¹' };
    function labelText(t) {
        return t.replace(/\\tfrac\{([^{}]*)\}\{([^{}]*)\}/g, '$1/$2')
            .replace(/\\mathrm\{([^{}]*)\}/g, '$1')
            .replace(/\\,/g, ' ')
            .replace(/\\([A-Za-z]+)/g, (m, n) => GREEK[n] || m)
            .replace(/_\{?(\d+)\}?/g, (m, d) => [...d].map(c => SUB[c]).join(''))
            .replace(/\^\{?([-\d]+)\}?/g, (m, d) => [...d].map(c => SUP[c] || c).join(''))
            .split(' = ').map(p => p.replace(/\s+/g, '')).join(' = ');
    }
    const roleClass = role => ({ given: 'c-given', unknown: 'c-unknown', answer: 'c-unknown' }[role] || 'c-ink');

    /* ------------------------------------------------------------------ compare_wires */
    // Every part that stands for a quantity sits in its own <g data-q="name">, so a formula can point at it.
    function compareWires(svg, fig, comp) {
        // each wire gets a column: the hanging wire, and beside it its cross-section (joined by a dashed cut line)
        const L = {};
        const layer = name => (L[name] = L[name] || el('g', { class: 'lay', 'data-layer': name }, svg));
        ['base', 'L', 'A', 'r', 'dots', 'F', 'stress'].forEach(layer);
        const top = 30, cy = 96;
        const part = (q, parent, cls = '') => el('g', { class: 'part ' + cls, 'data-q': q }, parent);
        const Rmax = Math.max(...comp.wires.map(w => w.xsec_r));
        let bottom = 0;
        comp.wires.forEach((w, i) => {
            const x0 = i * 180, x = x0 + 44, cx = x0 + 126;
            const lab = w.labels || {};
            const g = el('g', { class: 'wire-' + w.id }, L.base);
            text(g, x, 14, w.name, 'f-name');
            el('line', { x1: x - 34, y1: top, x2: x + 34, y2: top, class: 'f-ceil' }, g);
            for (let k = 0; k <= 6; k++) el('line', { x1: x - 32 + k * 11, y1: top, x2: x - 40 + k * 11, y2: top - 8, class: 'f-hatch' }, g);
            el('rect', { x: x - w.width / 2, y: top, width: w.width, height: w.length, class: 'f-wire m-' + w.material }, part(w.radius_q, g, 'p-wire'));
            const by = top + w.length;
            el('rect', { x: x - 19, y: by, width: 38, height: 20, rx: 3, class: 'f-block' }, g);
            bottom = Math.max(bottom, by + 58);
            // L: brace on the left
            if (lab.L) {
                const g2 = part(lab.L.q, L.L), bx = x - (w.width / 2 + 8);
                el('path', { d: `M${bx + 4},${top} h-4 V${by} h4`, class: 'f-brace ' + roleClass(lab.L.role) }, g2);
                text(g2, bx - 5, top + w.length / 2 + 4, labelText(lab.L.tex), 'f-lab ' + roleClass(lab.L.role), 'end');
            }
            // F: arrow below the load block
            if (lab.F) {
                const g2 = el('g', { class: 'grow' }, part(lab.F.q, L.F));
                el('rect', { x: x - 14, y: by + 20, width: 44, height: 38, class: 'hit' }, g2);
                el('line', { x1: x, y1: by + 20, x2: x, y2: by + 48, class: 'f-arrow ' + roleClass(lab.F.role) }, g2);
                el('path', { d: `M${x - 6},${by + 41} L${x},${by + 52} L${x + 6},${by + 41} Z`, class: 'f-head ' + roleClass(lab.F.role) }, g2);
                text(g2, x + 11, by + 45, labelText(lab.F.tex), 'f-lab ' + roleClass(lab.F.role), 'start');
            }
            // cross-section, drawn to the same scale as the wire width, joined to its wire by a dashed cut
            const R = w.xsec_r;
            el('line', { x1: x + w.width / 2 + 3, y1: cy, x2: cx - R - 4, y2: cy, class: 'f-cut' }, L.r);
            const ga = part(lab.A ? lab.A.q : w.radius_q, L.r, 'p-disc');
            el('circle', { cx, cy, r: R, class: 'f-xsec m-' + w.material }, ga);
            // r: radius line, label above the circle
            if (lab.r) {
                const g2 = part(lab.r.q, L.r);
                el('line', { x1: cx, y1: cy, x2: cx + R, y2: cy, class: 'f-rad ' + roleClass(lab.r.role) }, g2);
                text(g2, cx, cy - Rmax - 9, labelText(lab.r.tex), 'f-lab ' + roleClass(lab.r.role));
            }
            // A: the area label under the circle
            if (lab.A) text(part(lab.A.q, L.A), cx, cy + Rmax + 19, labelText(lab.A.tex), 'f-lab f-small ' + roleClass(lab.A.role));
            // dots: the same force shared over the cross-section (dot count scales with force, area with r^2)
            const gd = part(lab.stress ? lab.stress.q : w.radius_q, L.dots, 'p-dots');
            for (let k = 1; k <= w.dots; k++) {
                const rr = R * 0.8 * Math.sqrt(k / w.dots), a = k * 2.39996;
                el('circle', { cx: cx + rr * Math.cos(a), cy: cy + rr * Math.sin(a), r: 1.9, class: 'f-dot', style: `transition-delay:${k * 40}ms` }, gd);
            }
            if (lab.stress) text(part(lab.stress.q, L.stress), cx, cy + Rmax + 44, labelText(lab.stress.tex), 'f-lab f-big ' + roleClass(lab.stress.role));
            bottom = Math.max(bottom, cy + Rmax + 50);
        });
        svg.setAttribute('viewBox', `0 0 360 ${Math.ceil(bottom + 4)}`);
        return { pulse() { svg.querySelectorAll('.f-wire').forEach(r => { r.classList.remove('pulse'); void r.getBBox(); r.classList.add('pulse'); }); } };
    }

    /* ------------------------------------------------------------------ stress_strain */
    // Fritsch-Carlson monotone cubic -> SVG cubic Bezier segments (no overshoot between points)
    // startSlope: tangent at the first point (the slope of the straight O->P part, so the curve leaves P smoothly)
    function monotonePath(P, startSlope) {
        const n = P.length, d = [], m = [];
        for (let i = 0; i < n - 1; i++) d.push((P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0]));
        m[0] = startSlope === undefined ? d[0] : Math.min(startSlope, 3 * d[0]); m[n - 1] = d[n - 2];
        for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
        for (let i = 0; i < n - 1; i++) {
            if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
            const a = m[i] / d[i], b = m[i + 1] / d[i], s = a * a + b * b;
            if (s > 9) { const t = 3 / Math.sqrt(s); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
        }
        let path = '';
        for (let i = 0; i < n - 1; i++) {
            const h = (P[i + 1][0] - P[i][0]) / 3;
            path += ` C${P[i][0] + h},${P[i][1] + m[i] * h} ${P[i + 1][0] - h},${P[i + 1][1] - m[i + 1] * h} ${P[i + 1][0]},${P[i + 1][1]}`;
        }
        return path;
    }
    function stressStrain(svg, fig) {
        svg.setAttribute('viewBox', '0 0 360 270');
        const pts = fig.points, X0 = 44, Y0 = 214, W = 296, H = 186;
        const mx = Math.max(...pts.map(p => p.x)) * 1.08, my = Math.max(...pts.map(p => p.y)) * 1.18;
        const sx = x => X0 + x / mx * W, sy = y => Y0 - y / my * H;
        const L = {};
        const layer = name => (L[name] = L[name] || el('g', { class: 'lay', 'data-layer': name }, svg));
        ['regions', 'axes', 'curve', 'points'].forEach(layer);
        el('path', { d: `M${X0},${Y0 - H - 6} V${Y0} H${X0 + W + 6}`, class: 'f-axis' }, L.axes);
        text(L.axes, X0 + W, Y0 + 16, fig.x.label, 'f-cap', 'end');
        text(L.axes, X0 - 6, Y0 - H - 12, fig.y.label, 'f-cap', 'start');
        // data space: straight O->P, monotone cubic in data space from P on (then mapped; the map is affine so no overshoot)
        const P = pts.map(p => [p.x, p.y]);
        const seg = P.slice(1);
        const mono = monotonePath(seg, P[1][1] / P[1][0]).replace(/(-?[\d.]+),(-?[\d.]+)/g, (m, a, b) => `${sx(+a).toFixed(2)},${sy(+b).toFixed(2)}`);
        el('path', { d: `M${sx(0)},${sy(0)} L${sx(P[1][0])},${sy(P[1][1])}` + mono, class: 'f-curve' }, L.curve);
        pts.forEach((p, i) => {
            const kinds = [].concat(p.kind);
            if (!kinds.length || kinds[0] === 'origin') return;
            const g = el('g', { class: 'lay', 'data-layer': p.id }, L.points);
            g.classList.add('on-with-parent');
            el('circle', { cx: sx(p.x), cy: sy(p.y), r: 4, class: 'f-pt k-' + kinds[0] }, g);
            // labels sit off the curve: below-right while it rises, above the peak, below-left at fracture
            const at = kinds.includes('ultimate') ? [0, -10, 'middle'] : i === pts.length - 1 ? [-6, 16, 'end'] : [8, 14, 'start'];
            text(g, sx(p.x) + at[0], sy(p.y) + at[1], p.label || '', 'f-plab k-' + kinds[0], at[2]);
        });
        const byId = Object.fromEntries(pts.map(p => [p.id, p]));
        (fig.regions || []).forEach((r, i) => {
            const a = sx(byId[r.from].x), b = sx(byId[r.to].x), y = Y0 + 26 + i * 15;
            el('path', { d: `M${a},${y - 5} V${y} H${b} V${y - 5}`, class: 'f-region r-' + r.kind }, L.regions);
            text(L.regions, (a + b) / 2, y + 11, r.kind, 'f-rlab r-' + r.kind);
        });
        svg.setAttribute('viewBox', `0 0 360 ${Y0 + 30 + (fig.regions || []).length * 15}`);
        return { pulse() {} };
    }

    function create(host, figure, computed) {
        host.innerHTML = '';
        const svg = el('svg', { class: 'qxfig t-' + figure.type, role: 'img', 'aria-label': figure.caption || figure.type }, host);
        const api = figure.type === 'compare_wires' ? compareWires(svg, figure, computed)
            : figure.type === 'stress_strain' ? stressStrain(svg, figure) : null;
        if (!api) { host.textContent = 'Unknown figure type ' + figure.type; return { setLayers() {}, pulse() {}, focus() {}, onPick() {} }; }
        return {
            svg,
            setLayers(list, preview) {
                const on = new Set(list || []);
                svg.classList.toggle('preview', !!preview);
                svg.querySelectorAll('.lay').forEach(g => {
                    const name = g.getAttribute('data-layer');
                    g.classList.toggle('on', on.has(name) || (g.classList.contains('on-with-parent') && on.has('points')));
                });
            },
            pulse: api.pulse,
            // light up the parts for these quantities (only parts whose layer is showing); dim the rest
            focus(qs) {
                const on = new Set(qs || []);
                let any = false;
                svg.querySelectorAll('.part').forEach(p => {
                    const hit = on.has(p.dataset.q) && p.closest('.lay').classList.contains('on');
                    p.classList.toggle('hl', hit);
                    any = any || hit;
                });
                svg.classList.toggle('focusing', any);
                return any;
            },
            // tap a part -> cb(quantity name)
            onPick(cb) {
                svg.addEventListener('click', e => {
                    const p = e.target.closest('.part');
                    if (p && p.closest('.lay').classList.contains('on')) cb(p.dataset.q);
                });
            },
        };
    }

    window.QXSolFig = { create, labelText };
})();
