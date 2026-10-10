# LLM-authored reusable case sets: Motion in a Plane

This is the user's revised architecture, separate from the earlier calculation-driven chapter pool. **The LLM supplies every case value, answer, option and working.** Browser tools only bind supplied data, render figures, display stored steps and compare student responses with supplied answers. The browser loads neither `math-core.js` nor `solve-build.js` and makes no model/API/database call.

## Delivered trial

- Six blueprint families, nine variants, eighteen linked case sets, **27 questions**. All `in_review`; owner/subject approval remains pending.
- Isolated relations: force components and centripetal acceleration.
- Linked motion: projectile time/range and horizontal release.
- Reference-informed reasoning: same-speed launch comparison with an eliminated unknown, and river headings with perpendicular components.
- Each case is a complete consistent tuple. We never take a distance from one list and a time/speed from unrelated lists.
- Reusable wording uses `{{quantity_id}}`; case values are inserted literally. New unseen case sets require authoring, not live mathematical generation.
- Source provenance and abstract reasoning associations are in `sources.json`. Model payloads contain original abstract specifications, not source question wording. Most source tasks are only partly represented: this is a measured trial, not a complete chapter bank.

## Existing tools reused

`solve-view.js`'s `walkFlow` already accepts stored moves. Matching and formula selection use its existing walkthrough and the green/red/amber classes in `solve.css`. Additive numeric-entry and on-demand hints were added to the same renderer; the old choice path is retained. It also supports stored flows without loading the calculation engine.

`llm-case-flow.js` maps reviewed case data to these existing moves. Formula colours are based on supplied quantity roles; a found intermediate becomes known for the next stage. Figure `vectors` receives the supplied magnitude/angle; geometry is drawn, not inferred from prose. Numerical comparison and display formatting do not derive a physics answer. No generated code, `eval`, HTML or privileged TeX is accepted from the model.

Guided final numerical steps may use a 5% practice range. Component steps, intermediate calculations and MCQs use no percentage tolerance. A supplied wrong-option value is checked before "close". Guided first-try correctness, hints/retries, close completion and independent answers are recorded separately; none is labelled mastery. Independent multi-part questions require the earlier requested numeric values as well as the final MCQ. Numeric input supports the stated unit or a bare number; broader equivalent-unit/fraction parsing is not built in this trial.

## Authoring and review

`author.py` uses the configured Meta endpoint/key and records provider input/output tokens, elapsed request time and user-confirmed prices ($0.10/$0.20 per million). One explicit invocation means one paid call, with no automatic retry. Five calls were made: four returned usable drafts; the combined linked-motion call exhausted its output allowance with no visible draft. That call is included in the cost.

Raw requests and replies remain under `runs/`. `review.py` deterministically applies the explicit review edits; `review.json` preserves before/after/reason. In particular, Muse put answer placeholders in asks/hints, used value placeholders in formula choices, omitted units in a setting and repeated prompts. These were corrected before presentation. The displayed questions therefore are **reviewed output**, not untouched model output.

`check.py` independently recomputes the physics with plain Python closed forms. `trace.py` uses restricted arithmetic syntax/AST to check the supplied correct formula, substitution, worked line and each option's calculation. These are **authoring checks only**, not the runtime question generator. Unsupported syntax is rejected rather than executed. The reference is registered for these six families; it is not an arbitrary physics proof engine.

## Reproduce offline

From the repository root:

```sh
python experiments/qb/case_authoring/review.py
python experiments/qb/case_authoring/check.py
cp experiments/qb/case_authoring/bank.reviewed.json frontend/notes/data/qb/case-pilot/bank.json
python experiments/notes_gen/tests/test_llm_case_authoring.py
node experiments/notes_gen/tests/llm_case_flow.test.js
QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium python experiments/notes_gen/tests/llm_case_browser_check.py
python -m http.server 8014 --directory frontend
```

Open `/notes/llm-case-pilot.html`. All 27 guided flows, wrong/retry/hint, close, independent retry, all requested answers, phone width and actual coloured KaTeX have been exercised. Browser dependencies may require the platform's Chromium library path. The existing chapter's 380 served questions remain separate and unchanged.

## Costs, time and next use

`report.json` records exact Muse counts/cost and measured implementation elapsed time. **Codex billing counters are not exposed in this session**; Codex tokens/cost are unknown, not zero and not inferred from file size. Provider completion counts include whatever the provider bills as completion; no hidden/visible breakdown was supplied in the saved log. They must not be confused with the visible JSON size.

The human/subject review remains pending. The one-off elapsed time includes research, schema/adapter work, paid-call handling, review and tests. It is not a measured per-chapter production time. Estimates for 100,000 questions explicitly extrapolate this trial's numerical mix; they are not a quote for Classes 6–12 or all subjects.

Next: have the owner inspect the 27 questions and interaction. If accepted, measure additional case-only authoring on an already accepted family before extrapolating large-scale reuse savings. Add conceptual/multiple-correct/error-analysis types only when their reasoning and assessment structures are defined. Do not expand this numerical experiment into a second complete chapter engine.

No source files uploaded to models, no production-note edits, database writes, migrations, deployment or main merge. Supplied answer keys are visible in this practice preview; it is not secure exam delivery.
