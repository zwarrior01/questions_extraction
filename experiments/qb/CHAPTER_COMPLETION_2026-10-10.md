# Motion in a Plane: chapter practice ready for review

**Subsequent review:** see `REVIEW_FIXES_2026-10-10.md`. The review identified three missing core assessment formats. Five corrective versions now serve 350 questions; this original completion report records the earlier 340-question delivery, not a claim of complete coverage.

This completes the chapter's reusable practice implementation and whole-chapter local preview. It does **not** certify that every possible exam question is covered, approve content for students, or prove a student will solve a named institute's bank. All templates and instances remain `in_review`. The next gate is Claude/subject review, followed by student evidence and production integration.

## Delivered scope

- **19 served families, 60 variants, 340 representative instances.** Previously: 10 families and 130 instances. Nine new families add 206 instances; XY-CONST v2 replaces the 20-instance v1 pool with 24 instances.
- **10 retired versions, 122 instances**, still loadable. All 38 pre-existing template/pool files retain their exact Git blob hashes from `891327ddbb2bb623577bb1ea9a904617e9f4197f`.
- All ten chapter sections are in `notes-qb.html`'s preview fixture. The introduction needs no practice card; sections 3.2–3.10 have 13 cards in total, at most two per section, with further variants collapsed. Stripping these cards yields the original note JSON exactly.
- Existing original bank questions, production notes, `index.html`, database, migration proposals and deployment remain unchanged.

| Added family | What its variants exercise | Instances |
|---|---|---:|
| VEC-BASICS | Classification, signed scaling, sum/subtraction, normalization, coordinate diagram reading | 36 |
| MOTION-STATEMENTS | Universal conditions, counterexamples, definitions, assertion/reason, optional explanations | 26 |
| VEC-PRODUCTS | Dot/cross products, angle, three-row matching, scalar triple-product extension | 24 |
| DISP-2D | Displacement versus distance, averages, a closed route | 18 |
| GRAPH-VYT | Read time, use signed graph area, numerical MCQ | 18 |
| PROJ-SYNTHESIS | Maximum height, inverse speed/elevation, five linked quantities at a screen, minimum-speed optimization, MCQ | 36 |
| PROJ-INCLINE | Rotated axes, rebound at a smooth surface, optimal uphill range | 18 |
| RELATIVE-FRAMES | Rain and umbrella, two-observer inverse problem, a moving launch | 18 |
| UCM-TRANSFER | Period representation, finite-interval average versus instantaneous acceleration | 12 |

Relative velocity is marked as a NEET/JEE extension in the notes. Inclined projectiles, restitution, three-dimensional algebra and optimization are identified as extensions/advanced practice; author labels are not measured exam difficulty.

## Core chapter coverage

| Learning goal | Exercised by |
|---|---|
| Scalars/vectors; equality and zero cases | VEC-BASICS, MOTION-STATEMENTS |
| Position, displacement, distance | DISP-2D, XY-CONST |
| Scaling and vector addition/subtraction | VEC-BASICS, VEC-RESULTANT |
| Components, reference directions, signs, unit vectors | VEC-COMP, VEC-BASICS |
| Scalar and vector products | VEC-PRODUCTS, MOTION-STATEMENTS |
| Average/instantaneous velocity and acceleration | DISP-2D, VA-DIR, MOTION-STATEMENTS, UCM-TRANSFER |
| Uniform velocity/acceleration in Cartesian axes | XY-CONST, MOTION-STATEMENTS |
| Ideal projectile time, height, range, trajectory and unequal levels | PROJ-LEVEL, PROJ-HEIGHT, GRAPH-VYT, PROJ-SYNTHESIS |
| Comparing launches, inverse/possible/impossible questions | PROJ-COMPARE, PROJ-CONSTRAINED, PROJ-SYNTHESIS |
| Circular motion, direction, period/rpm and radius/diameter | VA-DIR, UCM-NUM, UCM-TRANSFER |
| Relative velocity | REL-VEL, RELATIVE-FRAMES |

The reviewed core syllabus areas now each have working practice. Individual reference questions can require extra combinations, proofs, representations or other chapters; see `BENCHMARK_COMPLETION_2026-10-10.md` for honest item-level limitations.

## Teaching and engineering changes

- The existing safe calculation engine gains three **named** operations: two-component magnitude, signed direction via atan2, and a dimension-checked square root. Inputs and output units must be compatible; negative radicands and zero-vector directions are rejected. No free-form executable expressions.
- Calculated MCQs/matching draw their distractors from named erroneous calculations. Every row needs four finite, distinct displayed values and exactly one correct answer. Choices remain neutral until a fresh answer is checked. MCQs have no numerical tolerance.
- Matching rows now explicitly identify the quantity being matched. A visual check found that using the common step title hid the individual row labels; this is fixed and covered by a browser test.
- Graphs and coordinate diagrams are drawn from instance values, with independently checked points/intercepts. Negative coordinates and labels are accommodated. Units with powers render correctly.
- Numeric substitutions in worked lines use explicit multiplication. Negative squared components have parentheses. These repairs fix presentation errors that a numerical answer test alone cannot catch.
- XY-CONST v2 has a **three-line** error-analysis solution, with a third dependent distance calculation. Old v1 stays unchanged. The error's mathematical form can still be a valid reasoning clue; equal typography is not a guarantee that no student can spot a pattern.
- Optional written explanations are saved and compared with key points after solving. They are explicitly **self-reviewed**, never automatically passed or included in independent-correctness results. This avoids an unvalidated free-text grading model.
- The attempts table's Reopen now names the specific record, including completed records. Previously a completed attempt silently started a new one. Reload and reopening preserve the student's explanation and self-review ticks. Ordinary practice buttons can still start a new attempt.
- The previously untested “recommended next” card label now has a browser check after actual guided completion.

The established 5% policy remains on only its existing configured guided steps; “close” remains separate from correct. New exact/rounded answers declare their checking rules. No blanket tolerance or mastery score was added.

## Evidence and source use

Read-only chapter metadata: 66 textbook-chunk records supplied concept/formula metadata. No student rows, database writes or bulk source-text ingestion. Current official syllabuses, the official Exemplar chapter and publicly available exam/publisher material were consulted for scope, reasoning and format comparison. The authoring assistant saw source text while checking coverage. Source questions, options, solutions and diagrams were not copied into template files or sent to a separate generation/model API. These are original specifications informed by reference reading, not a clean-room authoring claim. Provenance flags describe the template content; they do not certify source rights or imply the author never read Exemplar. No model API was called in this batch. Muse pricing is taken as confirmed by the owner; this batch adds no Muse charge.

Reading a source for a bounded comparison does not create permission to republish it, upload it in bulk to a model, or convert its bank. The new specifications use standard laws and original wording; this does not settle the provenance of older bank content or copied textbook notes.

## Verification

- Relevant Node suites: **84/84**, including 14 completion checks and the original guided solver.
- Existing pilot browser regression: **65/65** (the XY and card-count expectations were updated for the intentional new design).
- Earlier first-attempt/neutral-feedback browser regression: **10/10**.
- Completion browser suite: five tests; all **34 new variants** have a successful independent submission; matching, completed-record self-review, three-line errors, all practice sections and the recommendation transition are covered. The completed-record/label tests were corrected and rerun after failures.
- Independent Python reference: **462/462 stored instances**, including retired versions, and **103/103 hand cases** agree. Five additional tampering/counterexample tests pass.
- Strict KaTeX audit: **8,023 expressions**, zero parse errors. Four representative question types were visually inspected at 390 px with local KaTeX rendering; no page overflow or typesetting errors.
- Additional seed sweep: **6,800 candidates**, 6,313 pass, 487 correctly rejected by authoring rules, no generator crashes. This is robustness evidence, not a learning or difficulty study.
- `build_pool.js --check`: byte-identical question pools. Compatibility test compares all earlier template/pool hashes against the remote base.

Tests ran against a fetched snapshot of the exact pilot branch in this environment. The focused suites above were executed here; earlier reports of the entire backend/biology/chemistry suites are historical and were not re-executed in this batch. Chromium only; no Flutter/iOS/Safari claim.

## Review and remaining release gates

1. Review the questions and assumptions in `frontend/notes/data/qb/review/review-sheet.html`; record accept/change/reject in the existing review log. Claude's review alone is not an owner approval or a teacher's difficulty calibration.
2. Pay particular attention to signed answers, matching, graph areas, three-dimensional/impact extensions, inverse rain and optimization. The independent reference uses closed forms rather than the JavaScript chain; authored theorem truth still needs subject review.
3. Difficulty needs students or a qualified reviewer with lawfully accessible comparison sets. Context changes and new values check against memorization, but do not by themselves establish transfer or mastery.
4. Production storage, authentication/RLS, secure exam delivery and a student pilot remain separate integration work. The preview intentionally keeps answers and attempts in the browser.
5. Existing student-table access and earlier Exemplar provenance findings are still recorded in the older handover; this batch does not silently resolve or modify them.

## Reproduce / review with Claude

```sh
node experiments/qb/build_pool.js --check
python experiments/qb/reference.py
node --test experiments/notes_gen/tests/qb_core.test.js experiments/notes_gen/tests/qb_fixes.test.js experiments/notes_gen/tests/qb_generic.test.js experiments/notes_gen/tests/qb_stage2.test.js experiments/notes_gen/tests/qb_completion.test.js experiments/notes_gen/tests/guided_solve.test.js
python experiments/notes_gen/tests/test_qb_completion_reference.py
QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium python experiments/notes_gen/tests/qb_completion_browser_check.py
QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium python experiments/notes_gen/tests/qb_attempt_browser_check.py
```

The 65-check script needs a running static frontend server and can be pointed at it. The completion/attempt scripts start their own temporary localhost server. Browser/model/database dependencies are not used for generation. For strict maths rendering, install KaTeX 0.16.8 in a scratch directory and set `KATEX_MODULE` to its `dist/katex.js` before running `node experiments/qb/check_math.js`.

Preview: `/notes/qb-pilot.html`; `/notes/notes-qb.html?chapter=qb-0c443508&topic=3.8&src=files&qb=1` (other topics work similarly).

The historical Stage 2 review is explicitly pinned to its two v1 versions, so retiring XY-CONST v1 does not remove its questions from that sheet. A regression check retains all 36 original review instances.

Ask Claude to review the chapter diff from `891327ddbb2bb623577bb1ea9a904617e9f4197f` to the current branch head, the source-evidence limits, content reasoning, question/solution agreement, saved-record compatibility and student-facing feedback. Do not approve or deploy simply because tests pass.
