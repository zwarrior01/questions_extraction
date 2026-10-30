/* Maths motion: the maths tools on a scroll-driven page. One spec names a tool and its numbers; the page gives every
   move a stretch of scroll and the picture follows it continuously (scroll back to rewind, stop to freeze mid-move).

   Specs (the same in a numerical's line {maths: …} and in a theory block {tool: "maths", data: …}):
     {eq: "3x = 7", solve: "x", strategy: "decimal", blocked, mixed}   QXEqMotion: terms cross "=", factors cancel …
     {longdiv: [1, 3], places: 8}                                       QXLongDiv: long division past the point
     {tool: "fraction_bar", params: {…}, beats: 4}                      any figure tool with Play (notes' QXFigures):
                                                                        its play time spread over `beats` moves
     caption: "…" (optional) is shown under the picture.

   API
     QXMathMotion.html(spec, {beat: true})   -> HTML: the picture, then one empty scroll-stop span (class "mu") per third
                                                of a move. {beat: true} also gives them class "bt" (a theory tool's beats);
                                                {still: true} draws the finished picture with no stops (full working)
     QXMathMotion.finish(scope)              -> every picture in scope drawn finished (a tool shown all at once)
     QXMathMotion.moves(spec)                -> how many moves it has
     QXMathMotion.scrub(scope, px, STEP)     -> redraw every picture in scope: px is how far the reading line is below
                                                the first scroll stop of the scope's units list (see bind)
     QXMathMotion.bind(scope, units)         -> remember where each picture's first stop sits in the page's units list
     QXMathMotion.scrubTool(tool, px, STEP)  -> the same for one picture inside a tool that scrolls freely
     QXMathMotion.check(spec)                -> [] or a list of problems (the build calls it through node)
     QXMathMotion.ready(specs, base)         -> loads the notes' maths figure files when a spec uses {tool}
   Needs eqmotion.js and longdiv.js loaded first; figure tools need the notes' figure files (ready() loads them). */
(function (root) {
    'use strict';
    const UPM = 3;   // scroll stops per move: a move plays over three STEP_PX
    const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
    const specs = [];

    function engine(spec) {
        if (spec.eq) {
            const E = root.QXEqMotion;
            if (!E) throw new Error('eqmotion.js is not loaded');
            const P = E.plan(spec.eq, { solve: spec.solve, strategy: spec.strategy, blocked: spec.blocked, mixed: spec.mixed });
            return { n: Math.max(1, P.moves.length), draw: p => E.svg(P, p) };
        }
        if (spec.longdiv) {
            const L = root.QXLongDiv;
            if (!L) throw new Error('longdiv.js is not loaded');
            const P = L.plan(spec.longdiv[0], spec.longdiv[1], { places: spec.places });
            return { n: P.units.length, draw: p => L.svg(P, p) };
        }
        if (spec.tool) {
            const F = root.QXFigures, fam = F && F.families && F.families[spec.tool];
            if (!fam) throw new Error(`no maths figure tool called "${spec.tool}"`);
            const params = Object.assign({}, spec.params || {}), a = fam.animate;
            let end = 0;
            try { end = a ? +a.end(Object.assign({}, params, { [a.param || 'at']: 0 })) || 0 : 0; } catch (e) { end = 0; }
            const n = end > 0 ? Math.max(1, spec.beats || Math.round(end / 1.5)) : 1;
            return { n, draw: p => F.render(spec.tool, end > 0 ? Object.assign({}, params, { [a.param || 'at']: clamp(p / n, 0, 1) * end }) : params, { id: `mm${specs.indexOf(spec)}` }) };
        }
        throw new Error('a maths spec needs eq, longdiv or tool');
    }
    function check(spec) {
        try {
            const E = engine(spec);
            for (let k = 0; k <= E.n * 4; k++) { const s = E.draw(k / 4); if (/NaN|undefined/.test(s)) return [`frame ${k / 4} draws NaN`]; }
            if (spec.tool && root.QXFigures.validate) return root.QXFigures.validate(spec.tool, spec.params || {});
            return [];
        } catch (e) { return [e.message]; }
    }
    const moves = spec => engine(spec).n;

    function html(spec, opts = {}) {
        const k = specs.push(spec) - 1;
        let E, body;
        try { E = engine(spec); body = E.draw(opts.still ? E.n : 0); } catch (e) { return `<div class="mq mq-err">${esc(e.message)}</div>`; }
        const stops = opts.still ? '' : Array.from({ length: E.n * UPM }, (_, j) => `<span class="mu${opts.beat ? ' bt' : ''}" data-mq="${k}" data-j="${j}"></span>`).join('');
        return `<div class="mq${opts.still ? ' still' : ''}" data-mq="${k}"><div class="mq-art">${body}</div>${spec.caption ? `<p class="mq-cap">${esc(spec.caption)}</p>` : ''}<div class="mq-stops" aria-hidden="true">${stops}</div></div>`;
    }
    // the picture for spec k at progress p (in moves); redrawn only when it changes
    function draw(el, p) {
        const k = +el.dataset.mq, spec = specs[k];
        if (!spec) return;
        if (!el._E) { try { el._E = engine(spec); } catch (e) { return; } }
        p = clamp(p, 0, el._E.n);
        if (el._p != null && Math.abs(el._p - p) < 0.004) return;
        el._p = p;
        el.querySelector('.mq-art').innerHTML = el._E.draw(p);
    }
    function bind(scope, units) {
        scope.querySelectorAll('.mq').forEach(el => { const first = el.querySelector('.mu'); el._u0 = first ? units.indexOf(first) : -1; });
    }
    // px: how far the reading line is past the scope's first scroll stop; a move takes UPM stops
    function scrub(scope, px, STEP) {
        scope.querySelectorAll('.mq:not(.still)').forEach(el => {
            if (el._u0 < 0 || el._u0 == null) return;
            el.classList.toggle('in', px >= el._u0 * STEP);
            draw(el, (px - el._u0 * STEP) / (UPM * STEP));
        });
    }
    function scrubTool(tool, px, STEP) {
        const el = tool.querySelector('.mq:not(.still)');
        if (!el) return;
        el.classList.toggle('in', px >= 0);
        draw(el, px / (UPM * STEP));
    }
    function finish(scope) {
        scope.querySelectorAll('.mq').forEach(el => { const spec = specs[+el.dataset.mq]; if (!spec) return; el.classList.add('still'); draw(el, 1e9); });
    }

    const FILES = ['figures.js', 'math-core.js', 'figures-math.js', 'figures-math2.js', 'figures-math3.js', 'figures-math4.js', 'figures-math5.js', 'figures-geom.js'];
    const loaded = {};
    const script = src => loaded[src] || (loaded[src] = new Promise((ok, no) => {
        const s = document.createElement('script');
        s.src = src; s.charset = 'utf-8'; s.onload = ok; s.onerror = () => no(new Error(src));
        document.head.appendChild(s);
    }));
    async function ready(list, base = '../notes/') {
        if (!(list || []).some(s => s && s.tool)) return;
        if (!document.querySelector('link[href*="Kalam"]')) {
            const l = document.createElement('link');
            l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=Kalam:wght@400;700&display=swap';
            document.head.appendChild(l);
        }
        for (const f of FILES) if (!(f === 'figures.js' && root.QXFigures)) await script(base + f);
    }

    const api = { html, moves, scrub, scrubTool, bind, finish, check, ready, UPM };
    root.QXMathMotion = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
