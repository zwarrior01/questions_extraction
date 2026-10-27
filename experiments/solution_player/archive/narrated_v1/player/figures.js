/* Figure renderers for the solution player (SVG, no dependencies).

   QXSolFig.create(host, figure, computed) -> { setLayers(list), pulse() }
     figure    the spec's 'figure' block (type, states, labelled points ...)
     computed  the build's computed.figure block: every size and label here comes from the verified quantities,
               so the renderer never invents a number. Layers fade in or out with CSS when the state changes.

   Types
     compare_wires  two hanging wires, drawn to scale. Layers: base, L, r, F, dots, stress.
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
            .replace(/\^\{?([-\d]+)\}?/g, (m, d) => [...d].map(c => SUP[c] || c).join(''));
    }
    const roleClass = role => ({ given: 'c-given', unknown: 'c-unknown', answer: 'c-unknown' }[role] || 'c-ink');

    /* ------------------------------------------------------------------ compare_wires */
    function compareWires(svg, fig, comp) {
        svg.setAttribute('viewBox', '0 0 360 286');
        const L = {};
        const layer = name => (L[name] = L[name] || el('g', { class: 'lay', 'data-layer': name }, svg));
        ['base', 'L', 'r', 'dots', 'F', 'stress'].forEach(layer);
        const xs = [105, 255], top = 40, xsecY = 232;
        comp.wires.forEach((w, i) => {
            const x = xs[i], outer = i === 0 ? -1 : 1;
            const g = el('g', { class: 'wire-' + w.id }, L.base);
            text(g, x, 16, w.name, 'f-name');
            el('line', { x1: x - 46, y1: top, x2: x + 46, y2: top, class: 'f-ceil' }, g);
            for (let k = 0; k <= 8; k++) el('line', { x1: x - 44 + k * 11, y1: top, x2: x - 52 + k * 11, y2: top - 8, class: 'f-hatch' }, g);
            el('rect', { x: x - w.width / 2, y: top, width: w.width, height: w.length, class: 'f-wire m-' + w.material }, g);
            const by = top + w.length;
            el('rect', { x: x - 21, y: by, width: 42, height: 22, rx: 3, class: 'f-block' }, g);
            const lab = w.labels || {};
            // L: brace on the outer side
            if (lab.L) {
                const g2 = el('g', {}, L.L), bx = x + outer * (w.width / 2 + 9);
                el('path', { d: `M${bx - outer * 4},${top} h${outer * 4} V${by} h${-outer * 4}`, class: 'f-brace ' + roleClass(lab.L.role) }, g2);
                text(g2, bx + outer * 7, top + w.length / 2 + 4, labelText(lab.L.tex), 'f-lab ' + roleClass(lab.L.role), outer < 0 ? 'end' : 'start');
            }
            // F: arrow below the load block
            if (lab.F) {
                const g2 = el('g', { class: 'grow' }, L.F);
                el('line', { x1: x, y1: by + 22, x2: x, y2: by + 52, class: 'f-arrow ' + roleClass(lab.F.role) }, g2);
                el('path', { d: `M${x - 6},${by + 45} L${x},${by + 56} L${x + 6},${by + 45} Z`, class: 'f-head ' + roleClass(lab.F.role) }, g2);
                text(g2, x + 11, by + 46, labelText(lab.F.tex), 'f-lab ' + roleClass(lab.F.role), 'start');
            }
            // r: cross-section circle drawn to the same scale as the wire width, radius line toward the label
            const R = w.xsec_r;
            if (lab.r) {
                const g2 = el('g', {}, L.r);
                el('circle', { cx: x, cy: xsecY, r: R, class: 'f-xsec m-' + w.material }, g2);
                el('line', { x1: x, y1: xsecY, x2: x + outer * R, y2: xsecY, class: 'f-rad ' + roleClass(lab.r.role) }, g2);
                text(g2, x + outer * (R + 8), xsecY + 5, labelText(lab.r.tex), 'f-lab ' + roleClass(lab.r.role), outer < 0 ? 'end' : 'start');
            }
            // dots: the same force shared over the cross-section (dot count scales with force, area with r^2)
            const gd = el('g', {}, L.dots);
            for (let k = 1; k <= w.dots; k++) {
                const rr = R * 0.8 * Math.sqrt(k / w.dots), a = k * 2.39996;
                el('circle', { cx: x + rr * Math.cos(a), cy: xsecY + rr * Math.sin(a), r: 1.8, class: 'f-dot', style: `transition-delay:${k * 40}ms` }, gd);
            }
            if (lab.stress) text(L.stress, x, xsecY + 46, labelText(lab.stress.tex), 'f-lab f-big ' + roleClass(lab.stress.role));
        });
        text(L.r, 180, xsecY + 4, 'cross-sections', 'f-cap');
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
        if (!api) { host.textContent = 'Unknown figure type ' + figure.type; return { setLayers() {}, pulse() {} }; }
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
        };
    }

    window.QXSolFig = { create, labelText };
})();
