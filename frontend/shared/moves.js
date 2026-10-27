/* Moves: reusable animations for one '=' step of a worked formula. Written once; any page that shows a chain of
   equal expressions (the solution page now; notes and Solve-with-me can load the same file) gets them for free.

   The data comes from the build (experiments/solution_player/tools/moves.py), never typed by hand. Each piece of a
   chain is {tex, q, move?}; a move describes how this piece came from the one before it:
     substitute  {kind, q: [names], ann}             a symbol is replaced by its value: the value drops in, and a
                                                     note says what was put in ("put in  r₁ = 2r")
     cancel      {kind, q: [names], ann, prev_tex}   the same factor on top and bottom: the previous piece is struck
                                                     through first (its own scroll stop), then the result appears

   API (needs KaTeX through the km(tex) the page passes in):
     QXMoves.eqHtml(chunks, km)   -> HTML for one line: the pieces (class "pc", with data-qs), a marker (class "mv")
                                     before each piece that a cancel produces, and a row of notes ("anns")
     QXMoves.decorate(root)       -> after render: marks the symbols each substitution drops in
     QXMoves.sync(root, newest)   -> after the page shows/hides pieces (adds/removes class "in" on .pc and .mv):
                                     strikes through or restores, and shows the notes; 'newest' is the last piece shown
   Pieces and markers are the scroll stops: the page reveals them in DOM order. */
(function (root) {
    'use strict';
    const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const WORD = { substitute: 'put in', cancel: 'cancel' };
    let seq = 0;

    function eqHtml(chunks, km) {
        let pieces = '', anns = '';
        chunks.forEach((c, k) => {
            const mv = c.move, next = chunks[k + 1], id = mv ? `m${++seq}` : '';
            if (mv && mv.kind === 'cancel')
                pieces += `<span class="mv" data-mv="${id}" data-qs="${esc(mv.q.join(' '))}"></span>`;
            const sub = mv && mv.kind === 'substitute';
            const body = next && next.move && next.move.kind === 'cancel'
                ? `<span class="v0">${km('\\displaystyle ' + c.tex)}</span><span class="v1">${km('\\displaystyle ' + next.move.prev_tex)}</span>`
                : km('\\displaystyle ' + c.tex);
            pieces += `<span class="pc"${sub ? ` data-mv="${id}" data-subq="${esc(mv.q.join(' '))}"` : ''} data-qs="${esc(c.q.join(' '))}">${body}</span>`;
            if (mv) anns += `<span class="ann" data-for="${id}"><b>${WORD[mv.kind] || mv.kind}</b> ${km(mv.ann)}</span>`;
        });
        return `<div class="eq">${pieces}</div>` + (anns ? `<div class="anns">${anns}</div>` : '');
    }

    function decorate(scope) {
        scope.querySelectorAll('.pc[data-subq]').forEach(p => {
            const names = p.dataset.subq.split(' ');
            p.querySelectorAll('[data-q]').forEach(s => { if (names.includes(s.dataset.q)) s.classList.add('subq'); });
        });
    }

    function sync(scope, newest) {
        // a cancel marker that is shown strikes through the piece just before it
        scope.querySelectorAll('.mv').forEach(m => {
            let p = m.previousElementSibling;
            while (p && !p.classList.contains('pc')) p = p.previousElementSibling;
            if (p) p.classList.toggle('cx', m.classList.contains('in'));
        });
        // a note shows once its move has happened; the newest one is bright
        scope.querySelectorAll('.ann').forEach(a => {
            const t = scope.querySelector(`[data-mv="${a.dataset.for}"]`);
            const on = !!t && t.classList.contains('in');
            a.classList.toggle('on', on);
            a.classList.toggle('fresh', on && t === newest);
        });
    }

    root.QXMoves = { eqHtml, decorate, sync };
})(typeof window !== 'undefined' ? window : globalThis);
