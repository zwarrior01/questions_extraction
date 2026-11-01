/* formula_chain: how the formulas of one solution are connected.
   The formula we actually use is written first, with a boxed slot for every quantity that must be found first; each slot then
   gets its own row below (same number, same colour) holding the formula that finds it. Played over `at` (0 to 4 s):
   target formula, the slots appear, then the supporting formulas one by one.  Loaded after the figure library. */
(function (root) {
    'use strict';
    const F = root.QXFigures, R = F.mathtext, E = F.esc;
    const GK = /^(?:theta|alpha|beta|phi|omega|mu|pi|tau|lambda|sigma|rho|Delta)$/;
    const GR = { theta: 'θ', alpha: 'α', beta: 'β', phi: 'φ', omega: 'ω', mu: 'μ', pi: 'π', tau: 'τ', lambda: 'λ', sigma: 'σ', rho: 'ρ', Delta: 'Δ' };
    // a formula string -> a node of the shared maths kit: x_1 subscripts, x^2 powers, √(...) roots, |A| bars, greek words
    function fx(src, o) {
        const nodes = []; let i = 0;
        const sup = (b, s) => R.sup(b, R.t(s, o), o);
        while (i < src.length) {
            const c = src[i];
            if (c === ' ') { i++; continue; }
            if (c === '√' && src[i + 1] === '(') {
                let d = 0, j = i + 1;
                for (; j < src.length; j++) { if (src[j] === '(') d++; else if (src[j] === ')') { d--; if (!d) break; } }
                nodes.push(R.sqrt(fx(src.slice(i + 2, j), o), o)); i = j + 1; continue;
            }
            const m = /^(?:[A-Za-z]+|\d+(?:\.\d+)?|[^\s])/.exec(src.slice(i));
            let tok = m[0]; i += tok.length;
            if (/^[A-Za-z]+$/.test(tok) && GK.test(tok)) tok = GR[tok];
            let node;
            if (tok === '=' || tok === '+') node = R.row([R.gap(0.28), R.t(tok, o), R.gap(0.28)]);
            else if (tok === '·') node = R.row([R.gap(0.14), R.sup(R.t('', o), R.t('●', Object.assign({ scale: 0.62 }, o)), o), R.gap(0.1)]);   // a round raised dot: the font's · reads as a minus at this size
            else node = R.t(tok, o);
            while (src[i] === '_' || src[i] === '^') {
                const k = src[i]; let arg;
                if (src[i + 1] === '{') { const j = src.indexOf('}', i); arg = src.slice(i + 2, j); i = j + 1; } else { arg = src[i + 1]; i += 2; }
                node = k === '_' ? R.sub(node, R.t(arg, o), o) : sup(node, arg);
            }
            nodes.push(node);
        }
        return R.row(nodes, o);
    }
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    F.register('formula_chain', {
        title: 'How the formulas connect: the formula we use, and the formulas that find its missing quantities',
        use_when: 'A solution that needs a formula whose own inputs must be found by other formulas (cos θ = A·B / |A||B| needs A·B, |A| and |B|). Shows the target formula with a numbered, coloured slot for each missing quantity and, below, the formula that finds each slot.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            lhs: { type: 'string', required: true, desc: 'left side of the target formula, e.g. "cos θ"' },
            num: { type: 'array', required: true, desc: 'slot keys written in the numerator' },
            den: { type: 'array', desc: 'slot keys written in the denominator (leave out for no denominator)' },
            slots: { type: 'array', required: true, desc: '2 to 4 of {key, label, formula, color}: label as shown in the target formula ("A·B", "|A|"), formula the supporting formula ("A·B = A_x B_x + A_y B_y"), color a hex colour' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'main, slot-<key>, formula-<key>',
        example: { lhs: 'cos θ', num: ['AB'], den: ['A', 'B'], slots: [{ key: 'AB', label: 'A·B', formula: 'A·B = A_x B_x + A_y B_y', color: '#12717E' }, { key: 'A', label: '|A|', formula: '|A| = √(A_x^2 + A_y^2)', color: '#2F5BB7' }, { key: 'B', label: '|B|', formula: '|B| = √(B_x^2 + B_y^2)', color: '#9B5D12' }] },
        validate(p) {
            const e = [];
            if (typeof p.lhs !== 'string' || !p.lhs) e.push('lhs needed');
            if (!Array.isArray(p.slots) || p.slots.length < 2 || p.slots.length > 4) return e.concat('slots must be a list of 2 to 4');
            const keys = new Set();
            p.slots.forEach(s => {
                if (!s || !/^[A-Za-z0-9]+$/.test(s.key || '') || !s.label || !s.formula || !/^#[0-9a-fA-F]{6}$/.test(s.color || '')) e.push('each slot needs key, label, formula and a #rrggbb color');
                else keys.add(s.key);
            });
            [].concat(p.num || [], p.den || []).forEach(k => { if (!keys.has(k)) e.push(`slot ${k} is used in the formula but not listed`); });
            if (!Array.isArray(p.num) || !p.num.length) e.push('num needs at least one slot');
            if (!e.length) {
                const used = new Set([].concat(p.num, p.den || []));
                p.slots.forEach(s => { if (!used.has(s.key)) e.push(`slot ${s.key} is never used in the target formula`); });
                p.slots.forEach(s => { try { fx(s.formula, {}); fx(s.label, {}); } catch (x) { e.push(`${s.key}: ${x.message}`); } });
            }
            return e;
        },
        animate: { param: 'at', end: () => 4, label: 't', scroll: true },
        compute(p) { return { slots: p.slots.length }; },
        readout(p) { return p.slots.map(s => [s.label, s.formula, 'good']); },
        render(p, id, label) {
            const W = 400, SZ = 26, SS = 20, t = p.at == null ? 4 : p.at, ph = (a, b) => clamp((t - a) / (b - a), 0, 1);
            const by = Object.fromEntries(p.slots.map((s, i) => [s.key, Object.assign({ n: i + 1 }, s)]));
            const ink = '#1c2c44', box = k => { const s = by[k], n = fx(s.label, {}), m = R.measure(n, SZ); return { s, n, w: m.w + 16 }; };
            const nums = p.num.map(box), dens = (p.den || []).map(box), sum = a => a.reduce((x, b) => x + b.w, 0) + 8 * Math.max(0, a.length - 1);
            const lhs = fx(p.lhs + ' =', {}), lw = R.measure(lhs, SZ).w, fracW = Math.max(sum(nums), sum(dens)) + 20, hasDen = dens.length > 0;
            const total = lw + 12 + (hasDen ? fracW : sum(nums)), x0 = Math.max(10, (W - total) / 2), bar = 86, bh = 36;
            let g = '';
            const a0 = ph(0, 0.6);
            g += `<text x="${x0}" y="30" font-size="13" font-weight="700" fill="#64748b" opacity="${a0}">THE FORMULA WE USE</text>`;
            g += `<g data-figpart="${E(id)}:main" opacity="${a0}">${R.draw(lhs, x0, bar + 9, SZ, ink, 1).svg}`;
            const fx0 = x0 + lw + 12;
            if (hasDen) g += `<line x1="${fx0}" y1="${bar}" x2="${fx0 + fracW}" y2="${bar}" stroke="${ink}" stroke-width="2.4"/>`;
            g += '</g>';
            const place = (arr, cy) => { let x = hasDen ? fx0 + (fracW - sum(arr)) / 2 : fx0, out = ''; arr.forEach(b => { out += slot(b, x, cy); x += b.w + 8; }); return out; };
            const slot = (b, x, cy) => {
                const s = b.s, on = ph(1.2 + (s.n - 1) * 0.7, 1.7 + (s.n - 1) * 0.7), show = ph(0.6, 1.2), col = on > 0.01 ? s.color : '#9aa8ba';
                const tw = R.measure(b.n, SZ).w, tx = x + (b.w - tw) / 2;
                return `<g data-figpart="${E(id)}:slot-${E(s.key)}" opacity="${show}"><rect x="${x}" y="${cy - bh / 2}" width="${b.w}" height="${bh}" rx="9" fill="${on > 0.01 ? s.color + '18' : 'none'}" stroke="${col}" stroke-width="${2 + on}" ${on > 0.01 ? '' : 'stroke-dasharray="5 4"'}/>`
                    + R.draw(b.n, tx, cy + 9, SZ, on > 0.01 ? s.color : '#9aa8ba', 1).svg
                    + `<circle cx="${x + 2}" cy="${cy - bh / 2 + 1}" r="9" fill="${col}"/><text x="${x + 2}" y="${cy - bh / 2 + 5}" font-size="12" font-weight="800" fill="#fff" text-anchor="middle">${s.n}</text></g>`;
            };
            g += place(nums, hasDen ? bar - 30 : bar);
            if (hasDen) g += place(dens, bar + 30);
            const y0 = bar + (hasDen ? 30 : 0) + 56;
            g += `<text x="${x0}" y="${y0 - 16}" font-size="13" font-weight="700" fill="#64748b" opacity="${ph(1.1, 1.5)}">FIND EACH ONE FIRST</text>`;
            p.slots.forEach((s, i) => {
                const a = ph(1.2 + i * 0.7, 1.9 + i * 0.7), y = y0 + 20 + i * 52, n = fx(s.formula, {}), dy = (1 - a) * 12;
                g += `<g data-figpart="${E(id)}:formula-${E(s.key)}" opacity="${a}" transform="translate(0 ${dy.toFixed(1)})">`
                    + `<rect x="14" y="${y - 24}" width="${W - 28}" height="42" rx="10" fill="${s.color}12" stroke="${s.color}" stroke-width="1.5"/>`
                    + `<circle cx="34" cy="${y - 3}" r="11" fill="${s.color}"/><text x="34" y="${y + 1}" font-size="13" font-weight="800" fill="#fff" text-anchor="middle">${i + 1}</text>`
                    + R.draw(n, 56, y + 6, SS, ink, 1).svg + '</g>';
            });
            const H = Math.round(y0 + 20 + p.slots.length * 52 + 4);
            return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${E(label || 'How the formulas connect')}">${g}</svg>`;
        }
    });
})(typeof window !== 'undefined' ? window : globalThis);
