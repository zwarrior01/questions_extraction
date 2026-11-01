/* formula_chain: how the formulas of one solution are connected.
   The formula we actually use is written first, with a boxed, numbered slot for every quantity that must be found first; each slot
   then gets its own row below (same number, same colour) holding the formula that finds it. Played over `at` (0 to 4 s):
   target formula, the slots appear, then the supporting formulas one by one.
   The target is `lhs =` followed by `rhs`, a list of items: a plain string (written with R.parse), {slot:'key'} (optionally pow:2),
   or {frac:[items, items]}.  `num` / `den` are a shorthand for a single fraction of slots.  Loaded after the figure library. */
(function (root) {
    'use strict';
    const F = root.QXFigures, R = F.mathtext, E = F.esc, P = R.parse;
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const norm = p => (p.rhs ? p.rhs : [{ frac: [p.num.map(k => ({ slot: k })), (p.den || []).map(k => ({ slot: k }))] }]);
    const used = (items, out = new Set()) => { items.forEach(it => { if (it && it.slot) out.add(it.slot); else if (it && it.frac) { used(it.frac[0], out); used(it.frac[1], out); } }); return out; };
    function itemsOk(items, keys, e) {
        if (!Array.isArray(items) || !items.length) { e.push('an empty part in the target formula'); return; }
        items.forEach(it => {
            if (typeof it === 'string') { try { P(it); } catch (x) { e.push(x.message); } }
            else if (it && it.slot) { if (!keys.has(it.slot)) e.push(`slot ${it.slot} is used in the formula but not listed`); }
            else if (it && Array.isArray(it.frac) && it.frac.length === 2) { itemsOk(it.frac[0], keys, e); itemsOk(it.frac[1], keys, e); }
            else e.push('each item is a string, {slot} or {frac:[items, items]}');
        });
    }
    F.register('formula_chain', {
        title: 'How the formulas connect: the formula we use, and the formulas that find its missing quantities',
        use_when: 'A solution that needs a formula whose own inputs must be found by other formulas (cos θ = A·B / |A||B| needs A·B, |A| and |B|; a range needs the time of flight). Shows the target formula with a numbered, coloured slot for each missing quantity and, below, the formula that finds each slot.',
        subjects: ['Maths', 'Physics', 'Chemistry'],
        params: {
            lhs: { type: 'string', required: true, desc: 'left side of the target formula, e.g. "cos θ" or "L"' },
            rhs: { type: 'array', desc: 'right side as items: "u cos β", {slot:"T"}, {slot:"T", pow:2}, {frac:[[items],[items]]}. Use this or num/den' },
            num: { type: 'array', desc: 'shorthand: slot keys in the numerator of one fraction' },
            den: { type: 'array', desc: 'shorthand: slot keys in the denominator' },
            slots: { type: 'array', required: true, desc: '1 to 4 of {key, label, formula, color}: label as shown in the target ("A·B", "|A|"), formula the supporting formula written as text, color a hex colour' },
            at: { type: 'number', min: 0, desc: 'Play time, s' }
        },
        parts: 'main, slot-<key>, formula-<key>',
        example: { lhs: 'cos θ', num: ['AB'], den: ['A', 'B'], slots: [{ key: 'AB', label: 'A·B', formula: 'A·B = A_x B_x + A_y B_y', color: '#12717E' }, { key: 'A', label: '|A|', formula: '|A| = √(A_x^2 + A_y^2)', color: '#2F5BB7' }, { key: 'B', label: '|B|', formula: '|B| = √(B_x^2 + B_y^2)', color: '#9B5D12' }] },
        validate(p) {
            const e = [];
            if (typeof p.lhs !== 'string' || !p.lhs) e.push('lhs needed');
            if (!Array.isArray(p.slots) || p.slots.length < 1 || p.slots.length > 4) return e.concat('slots must be a list of 1 to 4');
            if (!p.rhs && !(Array.isArray(p.num) && p.num.length)) return e.concat('give rhs, or num (and den)');
            const keys = new Set();
            p.slots.forEach(s => {
                if (!s || !/^[A-Za-z0-9]+$/.test(s.key || '') || !s.label || !s.formula || !/^#[0-9a-fA-F]{6}$/.test(s.color || '')) e.push('each slot needs key, label, formula and a #rrggbb color');
                else { keys.add(s.key); try { P(s.formula); P(s.label); } catch (x) { e.push(`${s.key}: ${x.message}`); } }
            });
            if (e.length) return e;
            try { P(p.lhs); } catch (x) { e.push(x.message); }
            itemsOk(norm(p), keys, e);
            if (!e.length) { const u = used(norm(p)); p.slots.forEach(s => { if (!u.has(s.key)) e.push(`slot ${s.key} is never used in the target formula`); }); }
            return e;
        },
        animate: { param: 'at', end: () => 4, label: 't', scroll: true },
        compute(p) { return { slots: p.slots.length }; },
        readout(p) { return p.slots.map(s => [s.label, s.formula, 'good']); },
        render(p, id, label) {
            const W = 400, SZ = 26, SS = 20, BH = 36, t = p.at == null ? 4 : p.at, ph = (a, b) => clamp((t - a) / (b - a), 0, 1), ink = '#1c2c44';
            const by = Object.fromEntries(p.slots.map((s, i) => [s.key, Object.assign({ n: i + 1 }, s)]));
            // lay the target out: each part is {x, dy, kind, ...}; dy is the offset from the formula's baseline
            function lay(items) {
                let x = 0, up = 24, dn = 12; const parts = [];
                items.forEach(it => {
                    if (typeof it === 'string') { const n = P(it, {}), m = R.measure(n, SZ); parts.push({ kind: 'node', n, x, dy: 0 }); x += m.w; up = Math.max(up, m.up); dn = Math.max(dn, m.dn); }
                    else if (it.slot) {
                        const s = by[it.slot]; let n = P(s.label, {}); if (it.pow) n = R.sup(n, R.t(String(it.pow), {}), {});
                        const m = R.measure(n, SZ), w = m.w + 16; parts.push({ kind: 'slot', s, n, x, w, dy: 0 }); x += w + 4; up = Math.max(up, BH / 2 + 9); dn = Math.max(dn, BH / 2 - 9);
                    } else {
                        const A = lay(it.frac[0]), B = lay(it.frac[1]), w = Math.max(A.w, B.w) + 20, a = A.dn + 10 + A.up, b = B.up + 10 + B.dn;
                        const ay = -(10 + A.dn + 9), by2 = 10 + B.up + 9 + 9;
                        A.parts.forEach(q => parts.push(Object.assign({}, q, { x: x + (w - A.w) / 2 + q.x, dy: q.dy + ay })));
                        B.parts.forEach(q => parts.push(Object.assign({}, q, { x: x + (w - B.w) / 2 + q.x, dy: q.dy + by2 })));
                        parts.push({ kind: 'bar', x: x + 2, w: w - 4, dy: 0 }); x += w + 4; up = Math.max(up, A.up + A.dn + 19 + 4); dn = Math.max(dn, B.up + B.dn + 19 + 4);
                    }
                });
                return { parts, w: x, up, dn };
            }
            const L = lay(norm(p)), lhs = P(p.lhs + ' =', {}), lw = R.measure(lhs, SZ).w + 8, total = lw + L.w, x0 = Math.max(10, (W - total) / 2);
            const base = 56 + L.up;
            let g = `<text x="${x0}" y="30" font-size="13" font-weight="700" fill="#64748b" opacity="${ph(0, 0.6)}">THE FORMULA WE USE</text>`;
            g += `<g data-figpart="${E(id)}:main" opacity="${ph(0, 0.6)}">${R.draw(lhs, x0, base + 9, SZ, ink, 1).svg}</g>`;
            L.parts.forEach(q => {
                const x = x0 + lw + q.x, y = base + q.dy;
                if (q.kind === 'node') g += `<g opacity="${ph(0, 0.6)}">${R.draw(q.n, x, y + 9, SZ, ink, 1).svg}</g>`;
                else if (q.kind === 'bar') g += `<line opacity="${ph(0, 0.6)}" x1="${x}" y1="${base}" x2="${x + q.w}" y2="${base}" stroke="${ink}" stroke-width="2.4"/>`;
                else {
                    const s = q.s, k = s.n - 1, on = ph(1.2 + k * 0.7, 1.7 + k * 0.7), show = ph(0.6, 1.2), col = on > 0.01 ? s.color : '#9aa8ba', tw = R.measure(q.n, SZ).w;
                    g += `<g data-figpart="${E(id)}:slot-${E(s.key)}" opacity="${show}"><rect x="${x}" y="${y - BH / 2}" width="${q.w}" height="${BH}" rx="9" fill="${on > 0.01 ? s.color + '18' : 'none'}" stroke="${col}" stroke-width="${2 + on}" ${on > 0.01 ? '' : 'stroke-dasharray="5 4"'}/>`
                        + R.draw(q.n, x + (q.w - tw) / 2, y + 9, SZ, on > 0.01 ? s.color : '#9aa8ba', 1).svg
                        + `<circle cx="${x + 2}" cy="${y - BH / 2 + 1}" r="9" fill="${col}"/><text x="${x + 2}" y="${y - BH / 2 + 5}" font-size="12" font-weight="800" fill="#fff" text-anchor="middle">${s.n}</text></g>`;
                }
            });
            const y0 = base + L.dn + 48;
            g += `<text x="${x0}" y="${y0 - 16}" font-size="13" font-weight="700" fill="#64748b" opacity="${ph(1.1, 1.5)}">FIND ${p.slots.length > 1 ? 'EACH ONE' : 'IT'} FIRST</text>`;
            let rowTop = y0;
            p.slots.forEach((s, i) => {
                const a = ph(1.2 + i * 0.7, 1.9 + i * 0.7), n = P(s.formula, {}), m = R.measure(n, SS), h = Math.max(42, Math.round(m.up + m.dn + 18)), top = rowTop, cy = top + h / 2, dy = (1 - a) * 12;
                rowTop += h + 10;
                g += `<g data-figpart="${E(id)}:formula-${E(s.key)}" opacity="${a}" transform="translate(0 ${dy.toFixed(1)})">`
                    + `<rect x="14" y="${top}" width="${W - 28}" height="${h}" rx="10" fill="${s.color}12" stroke="${s.color}" stroke-width="1.5"/>`
                    + `<circle cx="34" cy="${cy}" r="11" fill="${s.color}"/><text x="34" y="${cy + 4}" font-size="13" font-weight="800" fill="#fff" text-anchor="middle">${i + 1}</text>`
                    + R.draw(n, 56, top + 9 + m.up, SS, ink, 1).svg + '</g>';
            });
            const H = Math.round(rowTop + 4);
            return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="${E(label || 'How the formulas connect')}">${g}</svg>`;
        }
    });
})(typeof window !== 'undefined' ? window : globalThis);
