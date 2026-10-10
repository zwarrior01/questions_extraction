# Claude review response: teaching and reference fixes

Review base: `11490e9080a92a6fc8fe53930dfb703f13652788`. This batch addresses the five important findings and several smaller findings. It does not certify complete chapter coverage, institute equivalence or readiness for production. All content is `in_review`.

## Changes to review

| Finding | Resolution |
|---|---|
| Explanation prompts reveal answers | MOTION-STATEMENTS v2 asks students to explain their choices neutrally. Key points remain after solving. No automatic text grading. |
| Height MCQs always have the same numeric rank | GRAPH-VYT v2 and PROJ-SYNTHESIS v2 sample from more named wrong calculations. Pool rules cap any rank at half the pool. Graph ranks are 2/3/4; synthesis ranks are 1/2/3. This removes the observed rule, without claiming options are immune to all guessing strategies. |
| Matching angle is the sole non-round option | VEC-PRODUCTS v2 calculates errors from an omitted dot term, wrong cross sign, supplementary angle and an extra halving. Four distinct displayed values are required. |
| Adjacent `+-`/`--` signs | VEC-PRODUCTS v2 puts signed numeric factors in parentheses in hints and working. Original v1 remains unchanged for saved attempts. |
| Reference copies a truth key | Removed the independent reference's `TRUE_STATEMENTS` set and the assertion/reason answer-code lookup. Supported statements now use identities, definitions and explicit mathematical counterexamples. The reference does not read template truth flags. See limits below. |
| XY wrong line not independently checked | Reconstructs wrong coordinate values and carried magnitude with Python closed forms, checks the first differing line, the correct line-selection option and each displayed result. Tests deliberately alter these separately. Applies to XY v1/v2/v3. |
| Thin assertion/reason sample | Eight cases, two instances each, all four verdicts four times each. Replaced the debated unrelated-projectile pair with a clearly unrelated vector pair. Scope assumptions depend on the case. Added separate reference cases for every assertion/reason situation. |
| XY never faults line 3 | XY-CONST v3 includes adding coordinates instead of taking magnitude. Six examples: two faults on each of the three lines. |
| Misleading wording | Single MCQ says “Choose”, not “Match”. Launch elevation is called height above landing level. |
| Correct option has ID `answer` | New calculated choices have neutral position IDs. Answers and correctness flags still reside in browser-readable JSON; this is practice, not secure exam delivery. Removing a DOM clue does not provide security. |
| Ambiguous provenance | New versions explicitly record `exemplar_consulted: true` and explain comparison use. Historical `exemplar_text_used: false` means no source wording was reproduced, not that source text was never read. No clean-room or copyright-clearance claim. |
| Browser coverage only tests successful answers | Added complete wrong submissions followed by retries for the 34 expansion variants, plus requested hints/guided retries in five representative formats. Multi-select incomplete submissions are tested separately by existing suites. |

## Reference limits and subject-review evidence

This is not a natural-language proof system. Supported statement IDs name reviewed mathematical propositions. A changed statement or new ID requires subject review. Finite examples cannot prove an arbitrary universal statement. The independent calculations exercise the supporting algebra and counterexamples; the following arguments supply the universal reasoning:

- Equal magnitude does not imply equal vector: `(2,0)` and `(-2,0)` have the same norm and different components.
- `|A+B| = |A-B|` iff `A·B = 0`: subtracting the squared norms gives `4 A·B`, including zero vectors.
- Negating a nonzero vector preserves norm and reverses direction. Opposite vectors cancel, refuting “the sum is always larger”. A zero vector has zero dot product with every vector.
- Constant nonzero speed gives path length `v0 Δt`; differentiating `v·v = v0²` gives `2 v·a = 0` wherever acceleration exists. Uniform circular motion is a counterexample to necessary zero acceleration or fixed velocity. A closed loop refutes necessary positive average velocity.
- Average velocity and average acceleration are definitions: net displacement/time and net velocity change/time. Integrating constant acceleration yields `v = u + a t`. For `vx=t²` on `[0,1]`, the average is `1/3` while the endpoint mean is `1/2`.
- At the top of a vertical throw, `v=0` but `a=(0,-g)`. An angled projectile changes velocity direction under constant downward acceleration.
- Assertion/reason: the truth of each claim is checked independently. Whether a reason *explains* an assertion remains an explicit subject judgement. The new vector pair uses the triangle inequality versus equal magnitudes of a vector and its negative; the two truths are independent. Constant horizontal velocity likewise does not establish equal vertical ascent/descent times. These explanation links are documented judgements, not computationally inferred causal claims.

The assertion/reason checker contains case specifications and explanation links, rather than a copied verdict table. It can catch disagreement with those specifications; it cannot detect every conceivable ambiguity in wording. No claim of fully automatic conceptual validation is made.

## Compatibility and scope

Five new versions replace their served predecessors: GRAPH-VYT v2, PROJ-SYNTHESIS v2, VEC-PRODUCTS v2, MOTION-STATEMENTS v2 and XY-CONST v3. Every existing template and question-pool file remains byte-identical, and retired versions still reopen. The historical Stage 2 sheet remains byte-identical with its original 36 questions. Notes fixtures point to new versions; production notes and `index.html` are untouched.

Current collection: **19 served families, 350 questions; 15 retired versions, 250 questions; 600 total stored instances, 129 authored reference cases**. No model calls, database writes, migration, deployment or main merge.

Remaining coverage work is explicit: velocity/acceleration from a position function; directly finding the trajectory equation `y(x)`; graphical triangle/parallelogram addition. Existing families exercise related ideas but do not directly assess these formats. Earlier “core chapter coverage” wording should be read as topic coverage, not complete assessment coverage.

Remaining smaller review points: broader direction/path variety, angular-speed display as rad/s, context-specific rain interpretation and broader browser/platform coverage. The validator and solver are reusable, but pool lists, figure mappings and family references still need chapter-specific configuration and authoring. Feeding formula/textbook chunks alone does not finish another chapter.

## Checks

Verified results:

- 91/91 focused Node tests (84 existing + 7 new). The git-status compatibility check initially needed subprocess permission; rerun passed. The snapshot comparison confirms that all 58 earlier template/pool files and the historical 36-question sheet remain unchanged.
- Independent Python reference: 600/600 stored instances and 129/129 authored reference cases agree. Five existing and three additional Python regression tests pass, including deliberately corrupted statement truths, fault metadata, selected lines and displayed values.
- New browser suite: 3/3 tests; complete wrong answers and retries for all 34 expansion variants, plus guided choice/number/matching/error retries and requested hints across five representative formats. The tests were corrected to distinguish an incomplete multi-select from a wrong complete answer, and to leave already-correct matching rows disabled.
- Existing browser suites: 65/65 pilot checks, 5/5 expansion checks and 10/10 attempt regressions. The notes integration check follows the newly served XY v3; the older versions are still explicitly tested by reopening.
- Strict KaTeX audit: 8,113 expressions, zero parse errors. Browser layout checks pass at 390/820 px. Chromium only.
- Rebuilding question pools is byte-identical. Historical Stage 2 review remains byte-identical with 36 original questions.

No whole-backend suite or device/Safari run is claimed. Reproduce the additional regressions with:

```sh
node experiments/notes_gen/tests/qb_review_fixes.test.js
python experiments/notes_gen/tests/test_qb_review_fixes_reference.py
QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium python experiments/notes_gen/tests/qb_review_fixes_browser_check.py
node experiments/qb/build_pool.js --check
python experiments/qb/reference.py
KATEX_MODULE=/scratch/katex/dist/katex.js node experiments/qb/check_math.js
```

Claude should review the full diff from the review base, especially the statement evidence, assertion/reason wording and sampled numerical options. Existing versions are deliberately preserved with their historical weaknesses when reopened.
