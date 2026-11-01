# Local verification report

Branch: `codex/mline-free-design`.
Entry point: `experiments/free_design/mline/pages/index.html`.
Scope: every supplied question, 3.1–3.26. Source text and options are preserved verbatim; holds are explicit. No source question, existing frontend file, notes tool, database or other branch was edited.

## Commands and actual output

```
$ node experiments/free_design/mline/tests/check_content.js
Content and figure checks: 3144 passed; 745 strings typeset; 574 sampled SVG frames; 26 questions covered.
Native MathML fraction-token regression: passed.

$ python3 experiments/free_design/mline/tests/check_physics.py
Independent physics checks: 39 passed (SymPy + exact rational arithmetic).
3.25 first arrival: 19.9587470834 s; 3.3264578472 cycles.

$ python3 experiments/free_design/mline/tests/check_browser.py
Browser checks: 1256 passed; 104 question/viewport combinations; 0 browser errors; 0 outside HTTP(S) requests.
File open: blocked by managed Chromium policy (ERR_BLOCKED_BY_ADMINISTRATOR)
Chromium local static server; widths 320, 400, 768, 1440; Verdana 20px; reduced motion; keyboard; storage blocked.
```

`python3 experiments/free_design/mline/tools/build_ledger.py` also completed and regenerated the page content and answer ledger. JavaScript syntax checks and `git diff --check` passed.

## What the checks establish

- The page bundle contains all 26 original questions and options unchanged. Every authored entry has reasoning and a takeaway. Every held or conditional entry has a source reason. Held MCQs have no guessed key.
- All 745 source/authored strings can be typeset with the offline MathML writer. A separate regression verifies the token semantics of an unbraced fraction followed by a power.
- All 14 custom motion modes render at 41 equally spaced times each (574 SVG frames), with finite geometry, declared parts and accessible numerical summaries. Invalid modes, nonfinite times and out-of-range times are rejected.
- Independent exact checks verify rates, derivatives, graph relations, the literal bird units, projectile clearance, relative velocity, drop estimates, piecewise braking, the monkey's first arrival, and both delayed-launch constraints. These checks do not infer answers from SVG coordinates.
- Chromium rendered all 26 questions at 320 × 740, 400 × 844, 768 × 1024 and 1440 × 1000. Each revealed its reasoning/result or hold without document-level horizontal overflow.
- For the 15 entries using interactive plots (14 distinct modes), the browser inspected 0%, 25%, 50%, 75% and 100% of the time/position domain at all four widths: 300 rendered frames. No SVG text extended outside its viewBox. Reset, End and accessible readouts were checked. A few long equations intentionally scroll within their own bounded formula slot; they do not widen the page.
- The browser also checked multiple-choice selection, multi-selection, explanatory feedback, the shared arithmetic SVGs, question navigation, search/filter, Escape and focus restoration, review-state persistence, blocked local storage, slider keyboard controls, play/pause and reduced-motion discrete stepping. Larger Verdana 20 px text was checked on 3.4, 3.5, 3.18, 3.19, 3.23, 3.24, 3.25 and 3.26 at 400 px.
- All outside HTTP(S) requests were intercepted and prohibited; none were attempted. Local requests were only the static page/assets served from the repository. A restrictive page CSP also disallows connections, frames/objects and external resource origins.

Machine-readable viewport results: `tests/artifacts/browser-report.json`.

## Visual inspection

Screenshots were actually opened and inspected, not just generated:

- Chapter home at 400 px and 1440 px.
- 3.5 at 400 px, with the round trip at its 4 s endpoint: distance 8 m, displacement 0 m; question choices, working, arithmetic and follow-up.
- 3.19 at 400 px: literal units, exact rational answers and clearly separate corrected-unit alternative.
- 3.23 at 400 px: all five subparts, the short-contact estimates and the held average-force inference.
- 3.24 at 400 px, at 5 s: final gap 11.25 m under the limiting-gap model, velocity plots, explicit uniform-braking condition and closest-approach derivation.
- 3.25 at 400 px, at first arrival: 20 m, 19.9587 s; cycle reasoning, fractions and powers after the MathML correction.
- 3.26 at 400 px: exact symbolic result, signed separation, numerical g examples and follow-up.

The first review found and corrected an overlapping home illustration label, a clipped long axis tick, a mobile equation-width issue, ambiguous selected/correct option colouring, an early numerical-answer heading and a TeX fraction parsing error. The final automated browser pass was run after the relevant fixes. Screenshots are retained locally under `tests/artifacts/` and ignored by Git; no PNGs are committed or uploaded, as TASK.md requires. The JSON check report is committed.

## Limits

The managed Chromium installation rejected `file://` navigation before the page ran. The tests therefore used a temporary loopback-only static server with the same relative asset paths. The page contains no `fetch`, XHR, WebSocket, API client, service worker, remote library or remote font, and its file-safe content is in ordinary script files; nevertheless, **direct file opening was not successfully tested in this environment**. No browser policy was bypassed.

No Safari/Firefox run, physical-phone session, screen-reader audit, print/PDF check, slow-network measurement or student learning study was performed. The sampled geometry checks and screenshots do not establish correctness at every possible browser font or intermediate frame.

Testability: Node, Python/SymPy and Chromium/Playwright were run successfully; direct file:// was blocked by managed policy and browser tests used loopback static serving; Safari, Firefox, physical phones, screen readers, printing, real weak connections and learning outcomes were not tested.
