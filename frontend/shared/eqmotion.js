/* Equation motion: an equation solved by moving its pieces across "=", drawn so every symbol can travel smoothly
   between steps. No rule is written anywhere: the motion carries it.

     a term crosses     the term lifts, arcs over "=", and its sign turns into its partner exactly as it passes the
                        equals sign (+ green ⇄ − red); the gap it left closes
     a factor crosses   a small × appears where it multiplied, it arcs over "=", turns into ÷ as it crosses, and a
                        fraction bar unrolls under the WHOLE other side while the factor settles beneath it
     blocked            a factor that shares its side with another term tries to lift, is held by a band tied to that
                        term, stretches it and snaps back; once that term has left, the factor crosses freely
     compute            the numbers of a side merge into their value

   Equations are written plainly: "x + 7 = 12", "3x = 12", "ab + c = d", "v = u + at". A term is a sign and factors (a
   number and single letters); a side may later gain a denominator (the factors divided into it).

   QXEqMotion.plan(text, {solve: 'x', blocked: true}) → {states, moves}   states[i] --moves[i]--> states[i+1]
   QXEqMotion.svg(plan, progress, opts)  → SVG for progress p ∈ [0, moves.length]: integer p rests on states[p];
                                           p = i + u is move i at fraction u (each move eases in and out)
   QXEqMotion.value(state, vars)         → [left, right] numbers (checks: every state must keep them equal)
   Runs in the browser and in Node. */
(function (root) {
    'use strict';
    const C = { ink: '#22357A', faint: '#9AA3B5', paper: '#FFF8DC', tile: '#E3EBFA', tileEdge: '#C9D6F0', move: '#B7791F',
        plus: '#1F8A4C', minus: '#C2402F', times: '#2F5BB7', div: '#7C3AED', band: '#C2402F', done: '#1F8A4C' };
    const FONT = "'STIX Two Text', 'Cambria Math', 'Times New Roman', serif";
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const lerp = (a, b, u) => a + (b - a) * u;
    const ease = u => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
    const n1 = v => Math.round(v * 10) / 10;
    const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const gcd = (a, b) => { a = Math.abs(a); b = Math.abs(b); while (b) [a, b] = [b, a % b]; return a || 1; };

    /* ---------------------------------------------------------------- the equation */
    let uid = 0;
    const fac = text => ({ id: `f${++uid}`, text: String(text), num: /^\d/.test(String(text)) });
    function parseSide(s) {
        const parts = s.replace(/\s+/g, '').replace(/−/g, '-').match(/[+-]?[^+-]+/g) || [];
        return {
            terms: parts.map(p => {
                const sign = p[0] === '-' ? -1 : 1, body = p.replace(/^[+-]/, '');
                return { id: `t${++uid}`, sign, factors: (body.match(/\d+|[a-zA-Z]/g) || []).map(fac) };
            }), den: []
        };
    }
    function parse(text) {
        const [l, r] = text.split('=');
        if (r == null) throw new Error(`"${text}" has no "="`);
        return { L: parseSide(l), R: parseSide(r) };
    }
    const clone = e => JSON.parse(JSON.stringify(e));
    const other = k => (k === 'L' ? 'R' : 'L');
    const has = (term, v) => term.factors.some(f => f.text === v);
    const sideHas = (side, v) => side.terms.some(t => has(t, v));

    /* ---------------------------------------------------------------- moves (each returns the next state) */
    function transpose(e, termId) {
        const n = clone(e), k = n.L.terms.some(t => t.id === termId) ? 'L' : 'R', i = n[k].terms.findIndex(t => t.id === termId);
        const [t] = n[k].terms.splice(i, 1);
        t.sign = -t.sign;
        if (n[other(k)].den.length) throw new Error('cannot add to a side that is divided (not needed here)');
        n[other(k)].terms.push(t);
        return n;
    }
    function divide(e, facId) {
        const n = clone(e), k = n.L.terms.some(t => t.factors.some(f => f.id === facId)) ? 'L' : 'R';
        const t = n[k].terms.find(tt => tt.factors.some(f => f.id === facId));
        const [f] = t.factors.splice(t.factors.findIndex(x => x.id === facId), 1);
        n[other(k)].den.push(f);
        return n;
    }
    // the numbers of a side become their value (whole number or a fraction in lowest terms)
    function compute(e, k) {
        const n = clone(e), s = n[k];
        let top = 0;
        s.terms.forEach(t => { top += t.sign * t.factors.reduce((p, f) => p * Number(f.text), 1); });
        const bot = s.den.reduce((p, f) => p * Number(f.text), 1), g = gcd(top, bot);
        const v = top / g, d = bot / g;
        s.terms = [{ id: `t${++uid}`, sign: v < 0 ? -1 : 1, factors: [fac(Math.abs(v))] }];
        s.den = d === 1 ? [] : [fac(d)];
        return n;
    }
    const numeric = s => s.terms.every(t => t.factors.every(f => f.num)) && s.den.every(f => f.num) && (s.terms.length > 1 || s.den.length > 0);

    // isolate the unknown: move the other terms across, then the factors that multiply it; numbers are worked out as
    // soon as a side is all numbers. With blocked: a factor first tries to leave while another term still holds it.
    function plan(text, opts = {}) {
        let e = parse(text);
        const v = opts.solve || 'x', states = [e], moves = [];
        const push = (mv, next) => { moves.push(mv); states.push(next); e = next; };
        if (!sideHas(e.L, v) && sideHas(e.R, v)) push({ kind: 'swap' }, { L: clone(e.R), R: clone(e.L) });   // the sides trade places
        let tried = false;
        for (let guard = 0; guard < 20; guard++) {
            const L = e.L, others = L.terms.filter(t => !has(t, v)), mine = L.terms.find(t => has(t, v));
            if (!mine) throw new Error(`${v} is not in "${text}"`);
            const extra = mine.factors.filter(f => f.text !== v);
            if (opts.blocked && !tried && others.length && extra.length) {
                tried = true;
                push({ kind: 'blocked', id: extra[extra.length - 1].id, holder: others[0].id }, e);
                continue;
            }
            if (others.length) { const t = others[others.length - 1]; push({ kind: 'transpose', id: t.id }, transpose(e, t.id)); }
            else if (extra.length) { const f = extra[0]; push({ kind: 'divide', id: f.id }, divide(e, f.id)); }
            else break;
            if (numeric(e.R)) push({ kind: 'compute', side: 'R' }, compute(e, 'R'));
        }
        return { text, solve: v, states, moves };
    }
    function value(e, vars) {
        const side = s => s.terms.reduce((a, t) => a + t.sign * t.factors.reduce((p, f) => p * (f.num ? Number(f.text) : vars[f.text]), 1), 0) / s.den.reduce((p, f) => p * (f.num ? Number(f.text) : vars[f.text]), 1);
        return [side(e.L), side(e.R)];
    }

    /* ---------------------------------------------------------------- layout: every symbol gets a place */
    // widths in em for the serif face: digits and italic letters ~0.5, operators ~0.62
    const wOf = (text, size) => String(text).length * 0.52 * size;
    const OPW = 0.66, GAP = 0.34;
    function layoutSide(side, x0, y0, s, key, out) {
        const fr = side.den.length > 0, ts = fr ? s * 0.86 : s, ty = fr ? y0 - 0.56 * s : y0;
        let x = x0;
        const row = [];
        side.terms.forEach((t, i) => {
            const shown = i > 0 || t.sign < 0, sw = OPW * ts;
            if (i > 0) x += GAP * ts;
            row.push({ id: `${t.id}:s`, text: t.sign < 0 ? '−' : '+', cx: x + sw / 2, y: ty, size: ts, op: shown ? 1 : 0, sign: t.sign, term: t.id, kind: 'sign' });
            if (shown) x += sw + GAP * ts;
            const tx0 = x;
            if (!t.factors.length) { row.push({ id: `${t.id}:1`, text: '1', cx: x + wOf('1', ts) / 2, y: ty, size: ts, op: 1, term: t.id, kind: 'f' }); x += wOf('1', ts); }
            t.factors.forEach((f, j) => {
                const w = wOf(f.text, ts);
                row.push({ id: f.id, text: f.text, cx: x + w / 2, y: ty, size: ts, op: 1, term: t.id, kind: 'f', italic: !f.num });
                x += w + (j < t.factors.length - 1 ? 0.04 * ts : 0);
            });
            out.tiles.push({ id: t.id, side: key, x: tx0 - 0.14 * ts, y: ty - 0.86 * ts, w: x - tx0 + 0.28 * ts, h: 1.12 * ts });
        });
        let width = x - x0;
        if (fr) {
            const dw = side.den.reduce((a, f) => a + wOf(f.text, ts), 0), bw = Math.max(width, dw) + 0.4 * s, shift = (bw - width) / 2;
            row.forEach(it => { it.cx += shift; });
            out.tiles.filter(tl => tl.side === key).forEach(tl => { tl.x += shift; });
            let dx = x0 + (bw - dw) / 2;
            side.den.forEach(f => { const w = wOf(f.text, ts); out.items[f.id] = { id: f.id, text: f.text, cx: dx + w / 2, y: y0 + 0.98 * s, size: ts, op: 1, kind: 'den', italic: !f.num }; dx += w; });
            out.bars[key] = { x1: x0, x2: x0 + bw, y: y0 - 0.3 * s };
            width = bw;
        }
        row.forEach(it => { out.items[it.id] = it; });
        return width;
    }
    function layout(e, W, y0, s) {
        const out = { items: {}, tiles: [], bars: {} };
        // measure first, then place centred
        const probe = { items: {}, tiles: [], bars: {} };
        const wl = layoutSide(e.L, 0, y0, s, 'L', probe), wr = layoutSide(e.R, 0, y0, s, 'R', probe), we = OPW * s, g = 0.5 * s;
        const x0 = (W - (wl + g + we + g + wr)) / 2;
        layoutSide(e.L, x0, y0, s, 'L', out);
        out.eqX = x0 + wl + g + we / 2;
        out.items.eq = { id: 'eq', text: '=', cx: out.eqX, y: y0, size: s, op: 1, kind: 'eq' };
        layoutSide(e.R, x0 + wl + g + we + g, y0, s, 'R', out);
        return out;
    }

    /* ---------------------------------------------------------------- drawing one moment */
    const glyph = (it, o = {}) => {
        const op = o.op != null ? o.op : it.op;
        if (op <= 0.01) return '';
        const col = o.color || C.ink, sc = o.scale || 1;
        return `<text x="${n1(o.x != null ? o.x : it.cx)}" y="${n1(o.y != null ? o.y : it.y)}" font-size="${n1((o.size || it.size) * sc)}" text-anchor="middle"${it.italic ? ' font-style="italic"' : ''}${o.weight ? ` font-weight="${o.weight}"` : ''} style="fill:${col}"${op < 1 ? ` opacity="${n1(op * 100) / 100}"` : ''}>${esc(o.text || it.text)}</text>`;
    };
    const tileSvg = (t, o = {}) => `<rect x="${n1(t.x)}" y="${n1(t.y)}" width="${n1(t.w)}" height="${n1(t.h)}" rx="${n1(t.h * 0.22)}" style="fill:${o.fill || C.tile};stroke:${o.stroke || C.tileEdge}" stroke-width="${o.sw || 1}"${o.op != null && o.op < 1 ? ` opacity="${n1(o.op * 100) / 100}"` : ''}/>`;
    const barSvg = (b, col = C.ink, w = 2.4) => (b.x2 - b.x1 > 0.5 ? `<line x1="${n1(b.x1)}" y1="${n1(b.y)}" x2="${n1(b.x2)}" y2="${n1(b.y)}" style="stroke:${col}" stroke-width="${w}" stroke-linecap="round"/>` : '');
    function beam(x, y, tilt = 0) {
        const a = tilt * Math.PI / 180, dx = 70 * Math.cos(a), dy = 70 * Math.sin(a);
        return `<g><line x1="${n1(x - dx)}" y1="${n1(y - dy)}" x2="${n1(x + dx)}" y2="${n1(y + dy)}" style="stroke:${C.ink}" stroke-width="3" stroke-linecap="round"/>`
            + `<path d="M${n1(x)},${n1(y)} l-9,15 h18 z" style="fill:${C.ink}"/></g>`;
    }

    // a smaller, faded copy of an earlier state (the last two steps stay in view)
    function staticState(e, W, y0, s, op) {
        const L = layout(e, W, y0, s);
        let g = '';
        Object.values(L.items).forEach(it => { g += glyph(it, { color: C.faint }); });
        Object.values(L.bars).forEach(b => { g += barSvg(b, C.faint, 1.6); });
        return `<g opacity="${op}">${g}</g>`;
    }

    function svg(P, progress, opts = {}) {
        const W = opts.width || 640, H = opts.height || 340, s = opts.size || 56, y0 = opts.y || 262, beamY = opts.beamY || 104;
        const n = P.moves.length, p = clamp(progress, 0, n);
        let i = Math.min(Math.floor(p), n - 1), u = p - i;
        if (n === 0) { i = 0; u = 0; }
        // each move plays in the middle of its scroll stretch, so it rests a little at both ends
        const m = n ? P.moves[i] : null, raw = clamp((u - 0.12) / 0.76, 0, 1), e = ease(raw);
        const A = layout(P.states[i], W, y0, s), B = layout(P.states[Math.min(i + 1, P.states.length - 1)], W, y0, s);
        let body = `<rect width="${W}" height="${H}" style="fill:${C.paper}"/>`;
        // the trail: the two steps before this one, small and faded at the top
        const done = p >= n ? n : i + (raw >= 1 ? 1 : 0);
        const trail = [];
        for (let k = done - 1; k >= 0 && trail.length < 2; k--) if (!(k > 0 && P.moves[k - 1].kind === 'blocked')) trail.unshift(k);   // a blocked try changes nothing: no repeated line
        trail.forEach((k, j) => { body += staticState(P.states[k], W, 30 + j * 34 + (trail.length === 1 ? 34 : 0), 24, j === trail.length - 1 ? 0.8 : 0.5); });
        body += beam(A.eqX + (B.eqX - A.eqX) * e, beamY, 0);
        if (!m || p >= n) return wrap(W, H, body + still(B, P, true));

        const arcH = opts.arc || 76, arcY = v => -arcH * 4 * v * (1 - v);
        let g = '';
        const at = (id, L) => L.items[id];
        if (m.kind === 'transpose') {
            const moving = id => A.items[id] && A.items[id].term === m.id;
            // tiles: the moving term's tile flies with it; the others slide to their new places
            A.tiles.forEach(t => {
                const tb = B.tiles.find(x => x.id === t.id);
                if (!tb) return;
                if (t.id === m.id) g += tileSvg({ x: lerp(t.x, tb.x, e), y: lerp(t.y, tb.y, e) + arcY(e), w: lerp(t.w, tb.w, e), h: t.h }, { fill: '#FDE7B0', stroke: C.move, sw: 1.4 });
                else g += tileSvg({ x: lerp(t.x, tb.x, e), y: lerp(t.y, tb.y, e), w: lerp(t.w, tb.w, e), h: lerp(t.h, tb.h, e) });
            });
            Object.values(A.items).forEach(a => {
                const b = at(a.id, B);
                if (!b) return;
                const x = lerp(a.cx, b.cx, e), y = lerp(a.y, b.y, e);
                if (!moving(a.id)) { g += glyph(a, { x, y, size: lerp(a.size, b.size, e), op: lerp(a.op, b.op, e) }); return; }
                const yy = y + arcY(e), crossed = (b.cx > a.cx) ? x > A.eqX : x < A.eqX;
                if (a.kind === 'sign') {
                    // the sign is always shown in flight, and turns into its partner exactly over "="
                    const flight = clamp(Math.min(raw, 1 - raw) * 8, 0, 1), op = Math.max(lerp(a.op, b.op, e), flight);
                    const near = 1 - clamp(Math.abs(x - A.eqX) / 40, 0, 1);
                    const txt = crossed ? b.text : a.text, sign = crossed ? -a.sign : a.sign;
                    g += glyph(a, { x, y: yy, op, text: txt, color: sign > 0 ? C.plus : C.minus, weight: 700, scale: 1 + 0.35 * near });
                } else g += glyph(a, { x, y: yy, color: C.move, weight: 700 });
            });
        } else if (m.kind === 'divide') {
            const a = A.items[m.id], b = B.items[m.id];
            A.tiles.forEach(t => { const tb = B.tiles.find(x => x.id === t.id); if (tb) g += tileSvg({ x: lerp(t.x, tb.x, e), y: lerp(t.y, tb.y, e), w: lerp(t.w, tb.w, e), h: lerp(t.h, tb.h, e) }); });
            Object.values(A.items).forEach(it => {
                if (it.id === m.id) return;
                const bb = at(it.id, B);
                if (bb) g += glyph(it, { x: lerp(it.cx, bb.cx, e), y: lerp(it.y, bb.y, e), size: lerp(it.size, bb.size, e), op: lerp(it.op, bb.op, e) });
            });
            const x = lerp(a.cx, b.cx, e), y = lerp(a.y, b.y, e) + arcY(e) * 1.3, crossed = (b.cx > a.cx) ? x > A.eqX : x < A.eqX;
            // the × it was hiding, then ÷ once it crosses; the ÷ becomes the bar
            const show = clamp(raw * 6, 0, 1) * (crossed ? clamp((0.85 - raw) * 5, 0, 1) : 1);
            const near = 1 - clamp(Math.abs(x - A.eqX) / 40, 0, 1);
            g += glyph({ text: crossed ? '÷' : '×', size: a.size * 0.7, op: 1, cx: 0, y: 0 }, { x: x - a.size * 0.62, y: y - a.size * 0.1, op: show, color: crossed ? C.div : C.times, weight: 700, scale: 1 + 0.4 * near });
            g += glyph(a, { x, y, size: lerp(a.size, b.size, e), color: crossed ? C.div : C.move, weight: 700 });
            // the bar unrolls under the whole other side once the factor has crossed
            const k = b.cx > a.cx ? 'R' : 'L', bar = B.bars[k];
            if (bar) {
                const old = A.bars[k], grow = old ? 1 : ease(clamp((raw - 0.5) / 0.38, 0, 1));
                const x1 = old ? lerp(old.x1, bar.x1, e) : bar.x1, x2 = old ? lerp(old.x2, bar.x2, e) : bar.x1 + (bar.x2 - bar.x1) * grow;
                g += barSvg({ x1, x2, y: old ? lerp(old.y, bar.y, e) : bar.y }, C.div, 3);
            }
            const keep = other(k);
            if (A.bars[keep]) g += barSvg(A.bars[keep]);
        } else if (m.kind === 'blocked') {
            const a = A.items[m.id], holder = A.tiles.find(t => t.id === m.holder);
            // it tries to leave (first half), is held by the band, and snaps back (second half, with a little bounce)
            const out = raw < 0.55 ? ease(raw / 0.55) : 1 - bounce((raw - 0.55) / 0.45), stretch = out;
            const tx = lerp(a.cx, A.eqX + 30, 0.8 * out), ty = a.y - 88 * out;
            A.tiles.forEach(t => { g += tileSvg(t, t.id === m.holder ? { stroke: C.band, sw: 1 + 2.4 * stretch } : {}); });
            Object.values(A.items).forEach(it => { if (it.id !== m.id) g += glyph(it); });
            const hx = holder.x + holder.w / 2, hy = holder.y + holder.h;
            if (out > 0.02) g += `<path d="M${n1(hx)},${n1(hy - 2)} Q${n1((hx + tx) / 2)},${n1(Math.max(hy, ty) + 30 * (1 - stretch))} ${n1(tx)},${n1(ty + 6)}" style="fill:none;stroke:${C.band}" stroke-width="${n1(6 - 3.5 * stretch)}" stroke-linecap="round" opacity="0.85"/>`;
            g += glyph(a, { x: tx, y: ty, color: C.move, weight: 700 });
            Object.values(A.bars).forEach(b => { g += barSvg(b); });
        } else if (m.kind === 'swap') {
            // the two sides slide past each other: the left one over the top, the right one underneath
            const inL = id => P.states[i].L.terms.some(t => id === t.id || id.startsWith(t.id + ':') || t.factors.some(f => f.id === id));
            A.tiles.forEach(t => { const tb = B.tiles.find(x => x.id === t.id); if (tb) g += tileSvg({ x: lerp(t.x, tb.x, e), y: lerp(t.y, tb.y, e) + (t.side === 'L' ? arcY(e) : -arcY(e) * 0.5), w: t.w, h: t.h }); });
            Object.values(A.items).forEach(a => {
                const b = at(a.id, B);
                if (!b) return;
                const dy = a.id === 'eq' ? 0 : inL(a.id) ? arcY(e) : -arcY(e) * 0.5;
                g += glyph(a, { x: lerp(a.cx, b.cx, e), y: lerp(a.y, b.y, e) + dy, op: lerp(a.op, b.op, e) });
            });
        } else if (m.kind === 'compute') {
            const k = m.side, gone = Object.values(A.items).filter(it => it.id !== 'eq' && !B.items[it.id] && isSide(A, it, k, P.states[i]));
            A.tiles.forEach(t => { if (t.side === k) return; const tb = B.tiles.find(x => x.id === t.id) || t; g += tileSvg({ x: lerp(t.x, tb.x, e), y: t.y, w: t.w, h: t.h }); });
            const res = Object.values(B.items).filter(it => !A.items[it.id]);
            const cx = res.length ? res.reduce((a2, r) => a2 + r.cx, 0) / res.length : A.eqX + 60;
            Object.values(A.items).forEach(it => {
                if (gone.includes(it)) g += glyph(it, { x: lerp(it.cx, cx, e), y: lerp(it.y, B.items.eq.y, e * 0.3), op: it.op * (1 - clamp((raw - 0.3) / 0.4, 0, 1)), color: C.ink });
                else { const bb = B.items[it.id] || it; g += glyph(it, { x: lerp(it.cx, bb.cx, e), y: lerp(it.y, bb.y, e), size: lerp(it.size, bb.size, e) }); }
            });
            if (A.bars[k]) g += barSvg({ x1: lerp(A.bars[k].x1, cx, e), x2: lerp(A.bars[k].x2, cx, e), y: A.bars[k].y }, C.ink, 2.4 * (1 - e));
            const tl = B.tiles.find(t => t.side === k);
            if (tl) g += tileSvg(tl, { op: clamp((raw - 0.45) / 0.4, 0, 1), fill: '#D9F2E2', stroke: C.done });
            res.forEach(r => { g += glyph(r, { op: r.op * clamp((raw - 0.45) / 0.4, 0, 1), color: C.done, weight: 700 }); });
            const ok = other(k);
            if (A.bars[ok]) g += barSvg(A.bars[ok]);
        }
        return wrap(W, H, body + g);
    }
    function isSide(L, it, k, state) {
        const terms = state[k].terms.map(t => t.id), den = state[k].den.map(f => f.id);
        return (it.term && terms.includes(it.term)) || den.includes(it.id);
    }
    const bounce = u => { u = clamp(u, 0, 1); return 1 - Math.pow(1 - u, 3) * Math.cos(u * Math.PI * 1.5) * 1; };
    function still(L, P, final) {
        let g = '';
        L.tiles.forEach(t => { g += tileSvg(t); });
        Object.values(L.items).forEach(it => { g += glyph(it); });
        Object.values(L.bars).forEach(b => { g += barSvg(b); });
        return g;
    }
    const wrap = (W, H, body) => `<svg viewBox="0 0 ${W} ${H}" class="eqm" role="img" aria-label="equation" font-family="${FONT}">${body}</svg>`;

    const api = { plan, svg, value, parse, layout, colors: C };
    root.QXEqMotion = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
