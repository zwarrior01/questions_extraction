# Shared grading and case repairs after Claude review

Scope: repair the shared interaction and the current 27-question numerical trial. This is not completion of every chapter question type. No paid model call, database write, migration, deployment or production-note change was made.

## Shared changes

- One numeric parser/checker is reused by guided and independent modes. It accepts ordinary/scientific numbers, simple fractions, Unicode minus, correctly grouped commas and compatible registered units. Ambiguous decimal commas and unsupported units are rejected; it does not evaluate student code.
- Correctness follows the authored step precision, irrespective of how many trailing zeros were typed. For example, 8.3 and 8.30 are the same value; 8.3 is not exact for an answer of 8.3333 requested to two places.
- A known wrong calculation is recognised within a small margin: max(half the last decimal unit, 0.1% of the mistake value), capped at half its distance from the correct value and only when nearer to the mistake. This runs before the 5% close allowance. Sign feedback runs before mistake feedback. A match is described as a possible method, never proof of the student's reasoning.
- Precision and guided tolerance are supplied per step. The adapter no longer selects tolerance from a family name. Intermediate values are red when they are the current target, then green when found; other unknowns remain amber. No percentage tolerance in independent questions or choices.
- After two misses, a guided number step offers Show me. Choosing it reveals the stored working and records a worked step, not independent correctness. Hints remain optional.
- Independent questions use a neutral option selection and Check all answers. Until every part is correct, feedback neither confirms the chosen option nor prints its working. Numeric and option responses have separate histories and misses. Guided-help requests retain those histories and end the independent attempt.

## Case corrections

All six families now have version 2. The 18 case sets still give 27 questions.

- The first horizontal-release case uses height 11.25 m and horizontal speed 4.5 m/s: t = 1.50 s and x = 6.75 m. Degenerate wrong methods have been removed.
- The complementary-angle/equal-range case remains because it is an important reasoning pattern. Its wrong choices now omit different factors and produce different results; we did not discard the legitimate equal-range case simply because inversion gives the same number there.
- Range comparison shows the range relation, shared-factor cancellation and sin(2 theta) relationship after the formula decision, never before it.
- Numerical option workings now have the dimensions of the requested quantity. More varied wrong calculations reduce the middle-by-size answers from 21/27 to 15/27. Rank counts smallest-to-largest: 4, 8, 7, 8. This is an observed improvement, not exam-difficulty certification.
- Circular cases have additional fractional results. Convenient exact results remain in foundational practice; long decimals are not used as a proxy for difficulty.

`repair.py` performs explicit authoring-only editorial corrections using the immutable v1 bank. This repair is not an untouched model response. `fixes.review.json` records 170 changed fields, including version/provenance/grading metadata and option values/workings. Original requests, provider replies and the original 29-field review are unchanged.

## Validation and compatibility

- 17 Python tests; 21 Node tests; 10 offline Chromium tests, including all 27 guided instances, known-mistake 35.01, signs, hints, worked steps, neutral independent retry, help records, equivalent units, phone layout and reopening.
- 261 independently recomputed arithmetic traces pass. Every printed equality is checked. Self-referential calculations are rejected. Incorrect formula/substitution choices are tested for coincidences with the correct number; none occurs in v2.
- 558 KaTeX expressions, zero errors; JSON Schema passes. An existing solve_twin_roles test file also passes with the changed shared view loaded.
- 116 historical-template/pool/production hashes match the earlier snapshot. The v1 archive matches the original bank byte-for-byte.
- Browser tests use optional local QB_KATEX_DIR and QB_SCREENSHOT_DIR. The colour/rendering test explicitly skips without local KaTeX rather than depending on an external CDN. The actual run used local KaTeX and skipped nothing.

Reproduce: `python experiments/qb/case_authoring/repair.py`, `python experiments/qb/case_authoring/check.py`, then the commands in README.md. The browser needs Playwright/Chromium; platform system-library settings may be necessary.

Version 1 is retained in `archive/bank.reviewed.v1.json` and browser `bank.v1.json`; current browser bank and `bank.v2.json` contain v2. New instance IDs include @2. New completed records store a question snapshot and seed. Reopen question starts another attempt with that saved question; the historical result is never changed. Old records lacking a snapshot load the original v1 bank. This is not unfinished-step restoration, and reopened questions are repeat practice, not fresh mastery evidence.

## Cost and next step

Additional Muse calls/tokens/cost: 0 / 0 / USD 0. Codex billing is unavailable, not zero. The original USD 0.01816 trial measurement stays in report.json; do not present it as the total cost of this fix or a measured marginal production cost.

All content remains in_review. Remaining work includes converting the agreed core patterns from the older bank, qualitative/graph/diagram coverage and student testing. The unit registry is finite, options are practice-visible, only components currently have figures, and the preview is not integrated with production or a server attempt store. A 5% guided close result remains an explicit pilot teaching choice, including exact-data questions; it is separate from correct. None of this establishes institute or exam equivalence.

For the next source review, upload the Motion in a Plane chapter PDF where possible. If supplying a large book, identify the edition and contents/chapter pages; chapter-only extraction keeps processing smaller. Do not commit institute PDFs to Git. Private VPS storage is optional; no VPS setup was changed here. Store source IDs and abstract concept/reasoning/representation tags, not source stems/options/diagrams, and do not send full source text to authoring models automatically.
