# How a student moves through a wordless solution (tried 2026-11-10)

The player (`engine.js`) takes `nav`: `tap | snap | scroll` (and, from the next commit, `flow`). Build all of them
side by side with `pilot/make_compare.py <out>` (landing page `pilot/landing.html`).

| form | files | how | result |
|---|---|---|---|
| buttons (first) | `engine_buttons.js`, `index_buttons.html` | play / back / next bar at the bottom | works; the owner wanted no buttons |
| scroll v1 | `engine_scroll_v1.js`, `index_scroll_v1.html` | page grows while scrolling, then jumps to the new line | owner: "pathetic" on laptop and phone |
| tap | `engine.js` nav=tap | one fixed screen; tap / swipe left = next, swipe right = back (stories) | robust everywhere in tests |
| snap | nav=snap | one fixed screen; page scroll is a stepper (CSS scroll snap, `scroll-snap-stop: always`); wheel taken over: one gesture = one step | one flick = one step on Android Chrome; iOS WebKit bug 223406 may skip; scrolling back undoes steps |
| scroll | nav=scroll | Scrollama-style: whole working laid out as invisible ghosts, lines appear at the reading line, page never changes length | no jumps, but steps need fixed scroll distance so lines sit far apart; earlier working slides under the pinned figure on phones |

Research behind it: NN/g "Scrolljacking 101" (disorients in task flows and on mobile), The Pudding (sticky via CSS, fixed
triggers, never change layout while scrolling, px step heights because phone toolbars change the height).

Lessons:
- pages published beside an artifact's index.html get no doctype: KaTeX refuses quirks mode, so every page needs its own head.
- headless QA runs on virtual time: CSS transitions never finish (QA mode turns them off).
- Chrome headless: CDP `Input.synthesizeScrollGesture` does nothing here; raw `Input.dispatchTouchEvent` touches work (`qa/swipetest.py`).
- with mandatory snap, a small mouse-wheel turn snaps straight back to the same point: take the wheel over.
