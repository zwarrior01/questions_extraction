# LLM-authored reusable case sets: Motion in a Plane

This is the user's revised architecture, separate from the earlier calculation-driven chapter pool. **The LLM supplies every case value, answer, option and working.** Browser tools only bind supplied data, render figures, display stored steps and compare student responses with supplied answers. The browser loads neither `math-core.js` nor `solve-build.js` and makes no model/API/database call.

## Current trial: reviewed version 2

The first reviewed bank is archived in `archive/bank.reviewed.v1.json` and browser `bank.v1.json`. `repair.py` writes reviewed v2 cases with no additional model call; its field-level edits are in `fixes.review.json`. Read `FIXES.md` for the review findings, changes and remaining scope. Original provider requests/replies, the v1 cost report and the 29 original review edits remain unchanged.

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

Guided final numerical steps may use a 5% practice range explicitly stored per step; intermediate/current-step targets are red and other unknowns amber. Component steps, intermediate calculations and MCQs use no percentage tolerance. A small neighbourhood of each supplied wrong-option value is checked before "close", capped to avoid overlapping the correct-answer region. Sign feedback takes priority. A numeric worked answer becomes available after two misses and is recorded as shown. Guided first-try correctness, hints/retries, close completion and independent answers are recorded separately; none is labelled mastery. Independent multi-part questions are submitted together. Before successful completion, feedback is neutral and does not reveal workings or confirm a single correct part. Each requested quantity has its own retry history; asking for guided help retains those histories and ends the independent attempt. Independent multi-part questions require the earlier requested numeric values as well as the final MCQ. Both guided and independent numeric entry use the same checker. It accepts fractions, Unicode minus and compatible units registered for this chapter. Formatting zeros do not affect correctness; numerical agreement still follows the stated precision. The registry is finite and will need extension for other quantities.

## Authoring and review

`author.py` uses the configured Meta endpoint/key and records provider input/output tokens, elapsed request time and user-confirmed prices ($0.10/$0.20 per million). One explicit invocation means one paid call, with no automatic retry. Five calls were made: four returned usable drafts; the combined linked-motion call exhausted its output allowance with no visible draft. That call is included in the cost.

Raw requests and replies remain under `runs/`. `review.py` deterministically applies the explicit review edits; `review.json` preserves before/after/reason. In particular, Muse put answer placeholders in asks/hints, used value placeholders in formula choices, omitted units in a setting and repeated prompts. These were corrected before presentation. The displayed questions therefore are **reviewed output**, not untouched model output.

`check.py` independently recomputes the physics with plain Python closed forms. `trace.py` uses restricted arithmetic syntax/AST to check the supplied correct formula, substitution, worked line and each option's calculation. These are **authoring checks only**, not the runtime question generator. Unsupported syntax is rejected rather than executed. The reference is registered for these six families; it is not an arbitrary physics proof engine.

## Reproduce offline

From the repository root:

```sh
python experiments/qb/case_authoring/repair.py
python experiments/qb/case_authoring/check.py
cp experiments/qb/case_authoring/bank.reviewed.json frontend/notes/data/qb/case-pilot/bank.json
python experiments/notes_gen/tests/test_llm_case_authoring.py
node experiments/notes_gen/tests/llm_case_flow.test.js
QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium python experiments/notes_gen/tests/llm_case_browser_check.py
python -m http.server 8014 --directory frontend
```

Open `/notes/llm-case-pilot.html`. The offline browser suite exercises all 27 guided flows, wrong-answer probes, hints, numeric worked steps, close completion, independent multi-part attempts, help records, old-question reopening and phone layout. Set `QB_KATEX_DIR` to a local KaTeX dist directory for the rendering test; without it, that test is explicitly skipped. Screenshots use optional `QB_SCREENSHOT_DIR`, not a hard-coded workspace. Browser dependencies may require the platform's Chromium library path. The existing chapter's 380 served questions remain separate and unchanged. Saved completed question records can reopen the same snapshot or the archived v1 question as a new attempt; this is not restoration of an unfinished step.

## Costs, time and next use

`report.json` records exact Muse counts/cost and measured implementation elapsed time. **Codex billing counters are not exposed in this session**; Codex tokens/cost are unknown, not zero and not inferred from file size. Provider completion counts include whatever the provider bills as completion; no hidden/visible breakdown was supplied in the saved log. They must not be confused with the visible JSON size.

The human/subject review remains pending. The one-off elapsed time includes research, schema/adapter work, paid-call handling, review and tests. It is not a measured per-chapter production time. Estimates for 100,000 questions explicitly extrapolate this trial's numerical mix; they are not a quote for Classes 6–12 or all subjects.

Next: have the owner inspect the 27 questions and interaction. If accepted, measure additional case-only authoring on an already accepted family before extrapolating large-scale reuse savings. Add conceptual/multiple-correct/error-analysis types only when their reasoning and assessment structures are defined. Do not expand this numerical experiment into a second complete chapter engine.

No source files uploaded to models, no production-note edits, database writes, migrations, deployment or main merge. Supplied answer keys are visible in this practice preview; it is not secure exam delivery.

## Core expansion after the uploaded reference study

The original 27-question trial and its measured Muse report are unchanged. The additive core bank supplies 97 more stored questions (72 numerical and 25 decision questions) across 16 families. Read [core/README.md](core/README.md) for scope, reproducible checks, source-study limits and separate cost figures. All 124 questions in this preview remain `in_review`. The new cases were authored by Codex with offline authoring arithmetic and independent checking, with no Muse calls. The browser still displays stored values only. Core steps add exact multiple-selection and conceptual/diagram decisions; formula selection is not forced onto qualitative tasks.
