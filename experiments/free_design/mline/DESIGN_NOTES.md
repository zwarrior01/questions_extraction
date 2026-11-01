# Motion, understood

Open `pages/index.html`. Keep the repository directory structure: the page uses relative paths to `frontend/notes/figures.js`, `frontend/notes/figures.css` and `frontend/shared/eqmotion.js`. No package installation, build step, server, account, CDN, remote font, API, upload or database is required by the page. The only browser storage is a best-effort local review mark and last-question identifier. Storage failure is harmless.

## The learning decision

A student should leave with a decision they can reuse: split at a turn; add times before averaging; subtract two velocities; ask what a graph's horizontal axis actually represents. A correct option by itself does not teach that decision.

The chapter starts with six conceptual entry points, while the chapter map retains all 26 questions in textbook order. The suggested first problem is the round trip, 3.5: it lets the student see distance accumulating while displacement returns to zero. The source question, including its units and options, stays intact. A short prediction prompt precedes the explanation. An optional MCQ choice is never timed or scored.

Revealing the explanation opens the entire argument. A green result, a linked motion/graph view where useful, short numbered steps, an explicit check of distractors, a reusable takeaway and a changed example form the reading path. Long problems get more steps; no arbitrary step limit forces several ideas into one paragraph. The final check changes one condition rather than asking for the original answer again. A student can mark a question reviewed without claiming mastery.

Missing evidence has its own visual state. Four entries are fully held; two have conditional results; one holds a subpart. They are searchable as “Source checks”, never given a guessed MCQ key. The 18 m/h in 3.19 is solved literally, with the likely km/h alternative clearly separated. The mathematical limits in 3.18 and the open-interval acceleration in 3.25 are distinguished from attained maxima.

## Phone and interaction decisions

- One column on a phone, with a persistent lower navigation bar and 44 px minimum button targets. On a wider screen the visual can remain beside the working. The page works at 320 px; it does not require landscape orientation.
- System sans-serif for reading and controls; a system serif for headings and mathematical content. No font download. Dark teal means motion/result, blue marks a comparison velocity, and rust marks an opposing quantity or model limit. Correct options also receive a written label: colour is not the only signal.
- A labelled range input is the primary animation control. Moving one clock updates the figure, marker and numerical readout together. Play is optional, pauses when the page is hidden, and stops at the model's end. Reduced-motion mode advances a small discrete step on an explicit tap instead of autoplaying. Reset and End make endpoints easy to compare.
- The argument does not disappear when the clock moves. The slider is an exploration of the same mathematics, not a timed substitute for reading it. Illustrative scales, normalized axes and collision impulses are labelled. An ideal impact is not assigned a finite acceleration at the jump.
- Native MathML keeps fractions and superscripts selectable, available without a library download and readable at normal body size. An exceptionally long formula can scroll inside its own bounded slot; the page itself does not scroll sideways. The text carries the same conclusion so the formula is not the only route to the idea.
- Keyboard operation includes choices, the time slider, chapter search, Escape to dismiss the map, focus restoration and a skip link. SVGs have descriptions; the slider has a numerical accessible value with the readouts. No automatic live-region announcements are emitted every animation frame.

## What I tried and changed

1. The first SVG axis formatter printed a long decimal for 4π. At 320 px it ran outside the plot. The normalized axis now uses its symbolic 4π label.
2. A mobile flex column initially sized itself to a long equation's intrinsic width. The working column now has an explicit width; only the formula can scroll locally.
3. Native search-field Escape handling did not consistently close the chapter dialog on the first press. The dialog now handles Escape explicitly and restores focus to its opener.
4. The initial round-trip heading revealed the numerical result before the student could choose. It now names the two totals without revealing their value. Selected wrong options and correct options also now have distinct written states.
5. Screenshot review caught an unbraced TeX fraction being parsed as a multi-digit numerator. The parser now follows single-token argument semantics; authored fractions use braces and a regression checks 2/3 followed by t³.
6. I did not build a compulsory tap-per-line slideshow. Keeping all revealed steps on the page allows comparison, revisiting and ordinary scrolling with one hand. I also did not load the complete figure/math catalogue: only the shared core, the arithmetic engine and the custom chapter tool are needed.

These were local implementation and review decisions, not an A/B study. No student learning or preference experiment was run.

## Existing tools: useful parts and limits

**Used:** `QXFigures` registration, parameter validation, deterministic SVG rendering and named parts were useful integration contracts. The custom `mline_lab` follows that contract, including an `at` parameter, `animate.end`, validation and `compute`. No existing registration was changed. `QXEqMotion` supplies the optional arithmetic traces for 4 + 4 and 72 ÷ 3.6; its exact decimal planning correctly produces 8 and 20.

**Considered from the catalogue/source:** `motion_plot`, `spring_block`, `spring_energy`, `vertical_throw` and `vt_area` cover much of the subject. For this design I needed one clock controlling multiple plots and text readouts, explicit open intervals at impacts, a first-arrival stop and labelled conditional models. A small local renderer was easier to audit as a single unit. This is not a claim that those library tools were browser-tested and failed.

**Where the existing approach was inconvenient:** the shared arithmetic SVG has a wide canvas and retains faint earlier states. On a small phone its intermediate history is less legible than native body-size working. I therefore kept it optional and left the main derivation as readable MathML. The existing figure stylesheet also defaults to handwriting fonts; the new tool explicitly uses the system font so it does not depend on font installation or network access.

**Tools worth considering for the library:**

- A general shared-clock motion inspector derived from `mline_lab`: multiple related curves, a scene, accessible readouts, an explicit observation interval and event markers that do not pretend a discontinuous derivative exists. Current chapter presets are reviewable examples, not a general formula parser.
- A closest-approach view with response delay and independently specified velocity histories. Its most important output is the maximum relative closure, not final stopping distances.
- A periodic-motion/first-arrival view that stops when a target is first reached, rather than rounding to a whole cycle or using net gain alone.
- A source-condition wrapper for a figure: “schematic”, “normalized”, “conditional”, and the unresolved input should travel with the view. This would prevent illustrative parameters from becoming accidental givens.

`math-text.js` is intentionally a tiny chapter-specific writer, not a proposed general TeX engine. It rejects unknown commands; a production authoring system should use a maintained offline math renderer or validate against a more complete grammar.

## Content and model review

`ANSWERS.md` contains all 26 results, the idea, tool, detailed derivations and hold reasons. `tools/author_content.py` is the authored source; it embeds the original `questions.json` verbatim in `pages/content.js` so opening a file never needs `fetch`. `tools/build_ledger.py` regenerates both that bundle and the answer ledger.

Mathematical checks are independent of SVG coordinates. The renderer samples floating-point positions only to draw curves and supply explicitly rounded exploratory readouts. Exact symbolic or rational reasoning establishes the answers. In particular:

- 3.19 keeps 18 m/h: meeting time 2000/1501 h, distance 72000/1501 km, displacement +36/1501 km.
- 3.24 has maximum closure 5/4 m at t = 5/4 s **only under constant braking**. Comparing the eventual 40 m and 50 m travel distances would miss the earlier closest approach.
- 3.25 first reaches 20 m at 19.9587470834 s, or 3.3264578472 six-second cycles. The plot stops there.
- 3.26 is solved with g left symbolic. The familiar 20 m/s, 10 m/s and 1 s example is explicitly conditional on g = 10 m/s².

## Reproduce the checks

From the repository root:

```sh
python3 experiments/free_design/mline/tools/build_ledger.py
node experiments/free_design/mline/tests/check_content.js
python3 experiments/free_design/mline/tests/check_physics.py
python3 experiments/free_design/mline/tests/check_browser.py
```

The first two need only Python standard library / Node respectively. The independent physics checks require SymPy. The browser checks require Python Playwright and Chromium (`CHROMIUM_PATH` can select an installed executable). They try `file://` first and use a temporary loopback static server only if the managed browser blocks file navigation. The fallback does not use an application server or API. Outside HTTP(S) requests are blocked and counted.

The local tests and screenshot inspection are recorded in `TEST_REPORT.md`; the machine-readable results are in `tests/artifacts/`. PNG screenshots stay local and are Git-ignored to respect the task's no-upload rule. No existing frontend files, notes tools, source questions or other branches were changed.

Testability: Node, Python/SymPy and Chromium/Playwright were run; direct file:// navigation was blocked by managed browser policy, so browser checks used a loopback static server. Safari, Firefox, physical phones, screen readers, and real weak-connection performance were not tested.
