# Chapter 3: bounded stored-case core expansion

App Chapter 3 is **Motion in a Plane**, numbered Chapter 4 in the uploaded source. This adds 97 original questions in 16 families: 72 numerical questions (24 variants, three complete cases each) and 25 conceptual/diagram questions. The previous six-family, 27-question trial is unchanged, so the combined case preview has **124 questions in 22 families**, all `in_review`.

This is the agreed stopping point for a core student trial, not a claim to cover every Aakash/Exemplar question, every exam format, or current NEET/JEE difficulty. Owner review and a student trial remain necessary. `coverage.json` distinguishes present core topics, older-bank content and deferred patterns. The old calculation-driven chapter bank is separate and unchanged.

## What students practise

- Identify quantities, choose a relationship, select a substitution, then enter a value.
- Components, vector addition/subtraction/unit vectors, resultant, scalar/vector products and angle.
- Average speed versus average velocity; average acceleration; constant acceleration in two coordinates.
- Differentiate a supplied position function; eliminate time for the trajectory equation.
- Projectile maximum height, inverse launch, two visits to one height, obstacle clearance and reachability.
- Circular period → angular speed → speed → acceleration.
- Read acceleration from a velocity–time slope and height from area.
- Interpret triangle/parallelogram diagrams, choose velocity/acceleration directions, select all valid statements and judge assertion/reason items.

The first trial already supplies level-ground time/range, horizontal release, launch comparisons and a river extension. Conceptual questions use decisions rather than artificial formula/substitution steps. Assertion/reason includes all five possible verdicts; this practice format is not advertised as an official exam format.

## Architecture and reuse

`bank.json` contains every question, complete numerical tuple, answer, option, concise working, precision rule and figure parameter. A complete tuple is sampled as a unit; unrelated distance/time/speed lists are never combined. Shared strategies are recorded in `coverage.json`; each chapter still needs its own relations, contexts, cases and references.

`build.py` is **offline authoring**, not a runtime generator. Codex authored the wording/specifications and used offline arithmetic to materialise the supplied cases. This batch made **no Muse calls**. Future LLM output can use the same reviewed JSON format. `check.py` independently recomputes from definitions using SymPy and geometry; it does not import the builder or runtime solver. Its expression audit additionally checks formulas, substitutions, printed equality and units. Unsupported syntax is rejected.

The browser uses only stored JSON and the existing `solve-view.js`, colour styling and figure tools. It compares responses to stored answers; it performs no physics calculation. New select-all support is additive and preserves the existing grouped given-matching interface. Computation in drawing tools is geometry from explicit supplied parameters. The graph and vector-construction figures use the existing graph tool; no new figure tool was needed.

Guided numerical tolerance remains opt-in per step. This core set uses 5% only on selected final projectile/circular calculations. Signs, earlier component steps, choices and all independent questions remain strict. A numerically close response is kept separate from correct; it is not evidence of a correct method or mastery. Working is revealed after the relevant response or explicit help. Independent multi-part responses receive neutral feedback until the whole set is correct, with separate per-part histories. After repeated misses, Show me is available and recorded as worked help.

Completed saved snapshots reopen as a **new attempt** on the same stored question; unfinished-step restoration is not implemented. Answer keys remain in browser data, so this is practice, not secure graded examination delivery.

## Reference study and provenance

`reference-study.json` stores source metadata, PDF page/item IDs and abstract reasoning tags only. The owner-uploaded 114-page package includes 403 indexed entries across Units & Measurements, Motion in a Straight Line and Motion in a Plane (131 in the last chapter). Representative workings and seven pages were inspected visually. **All 403 source answers were not recomputed.** The 44 merged patterns (20 for Motion in a Plane) are representative, not an exhaustive equivalence score.

The private PDF and extracted source text remain outside this repository and were not sent to Muse. No source stems, options, solutions or diagrams are copied into this bank. Source mistakes were observed, so source solutions are not a correctness oracle. Publication edition and past-paper attributions were not independently verified. No fresh official syllabus or paper benchmark was established in this batch. Studying abstract ideas does not itself establish permission to reproduce source material.

The reference's historical `existing_chapter_bank_relation` fields describe the bank **before** this expansion; use `coverage.json` for current status. General strategies across the three chapters informed given-identification, sign/frame conditions, representations, inverse questions and tolerance exclusions. The other two chapters have not been built.

## Reproduce and review

From the repository root:

```sh
python experiments/qb/case_authoring/core/build.py
python experiments/qb/case_authoring/core/check.py
python experiments/notes_gen/tests/test_llm_case_core.py
node experiments/notes_gen/tests/llm_case_core.test.js
QB_KATEX_DIR=/path/to/katex/dist node experiments/qb/case_authoring/audit_math.js core/bank.json core/math-audit.json
QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium QB_KATEX_DIR=/path/to/katex/dist python experiments/notes_gen/tests/llm_case_core_browser_check.py
python -m http.server 8014 --directory frontend
```

Open `/notes/llm-case-pilot.html` for practice, `/notes/llm-case-core-review.html` for every question with its answers and concise option workings. Review decisions stay in this browser and export as JSON; they do not publish content or automatically alter status. The core file is optional: if absent or invalid, the original 27-question trial remains available.

`validation.json`, `math-audit.json`, `compatibility.json` and `report.json` record checks and costs. Numerical references cover all stored cases, including diagram geometry and assertion counterexamples. Human judgement of proof explanations, plausible distractors, usefulness and difficulty remains pending. Scaling-derived fallback distractors exist and may be weaker than misconception-specific ones; the owner review exposes their actual calculations.

## Cost and stopping point

Additional Muse calls/input/output/cost: **0 / 0 / 0 / $0**. Runtime model calls: zero. Codex token/cost counters are unavailable, not zero. The earlier measured Muse trial cost remains $0.01816 at the user-confirmed $0.10 input / $0.20 output per million tokens. This batch measures implementation elapsed time separately and does not infer a per-chapter production rate.

Next: owner/Claude review of this finite batch, then a small student trial. Advanced pursuit, curvature, inverse river-flow and extended source-specific figures remain deferred. Older raised/inclined launches, rain/umbrella, error-analysis and matching are not converted here. No claim that solving these questions guarantees solving institute material.

No database writes, migrations, deployment or production-note edits. Do not broaden this batch while reviewing it.
