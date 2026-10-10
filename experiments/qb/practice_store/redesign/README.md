# Phase 1: Guided Solve owner review

**Latest owner correction:** numerical worked steps now show the formula → substituted values → result. See [the formula follow-up](formula-followup/README.md). The current preview loads `phase1-bank.v3.json`; the original Phase 1 bank below remains frozen for earlier attempts.

The completed activity also shows [a full solution recap with per-step variable colours](solution-followup/README.md): givens, what to find, formulas, substitutions and results. This renderer addition preserves all question payloads and hashes.

**Stop here for owner review.** Five new family versions, 22 questions (15 numerical, 7 decision), all `in_review`. No paid model API calls. The other 102 questions are unchanged and await Phase 2. No database migration, insert, approval, deploy or merge was performed.

## Try the page

From the repository root:

```sh
python3 -m http.server 8014 --bind 127.0.0.1 --directory frontend
```

Open **http://localhost:8014/notes/case-guided.html**. Pick a question and use **On your own** or **Dark theme**. Internet access to the existing KaTeX CDN is needed for normal maths rendering; tests used local KaTeX. This static preview does not call the database or a model. Earlier questions and saved attempts reopen at `http://localhost:8014/notes/llm-case-pilot.html`.

## What changed

- The card, tab, chips, help and answer layout reuse `solve-guided.css` (design A). Neither `solve-guided.js` nor its browser calculation chains are loaded.
- Givens use value cards and quantity slots: at most six slots, and only asked quantities get `?`. Cards show bare values so unique units cannot identify the answer; full units stay in the question and confirmed chips. Equal given values can use the same card. No invented distractor cards.
- Each numerical tab teaches one physics idea. Formula choice appears only where it teaches projection or the sign/factor in vertical displacement. Substitution choices are removed; every tab has a hint, worked reveal and **Use the worked value and go on**.
- Range now asks for time then range, showing component substitutions in the worked steps. Obstacle clearance has four tabs, with time and height as intermediates rather than extra requested answers.
- Question stems use real objects and KaTeX-formatted values/units. Given phrases are highlighted; only the asked phrase is underlined. Clearance uses `Δh`.
- Decision tabs have three or four plausible options and immediate one-line wrong-choice reasons. Zero velocity is retained **only at the highest point**, where it is a real misconception about the surviving horizontal component. “Every angle” and arbitrary clearance multipliers are removed.
- On your own shows neither tabs nor help before submission. No tolerance applies. Wrong attempts and first-attempt outcome are retained separately. New attempts preserve the exact plan and current progress in the browser.

## Measured interaction comparison

Required responses count matches, relation choices and numeric answers. Gesture totals also count two card/slot taps, Check, typing and Next/Finish. Optional hints/retries and choosing a question/mode are excluded. The new component exercise has one extra gesture because matching uses two taps; we are not claiming that every question has fewer clicks.

| Family / variant | Required responses, before → after | Tap/type/check actions, before → after | Tabs after |
|---|---:|---:|---:|
| components / x | 6 → 5 | 11 → 12 | 2 |
| components / y | 6 → 5 | 11 → 12 | 2 |
| projectile / flight_time | 11 → 8 | 20 → 19 | 3 |
| projectile / range | 17 → 7 | 34 → 18 | 3 |
| core_obstacle / clearance | 17 → 10 | 30 → 24 | 4 |
| core_motion_reasoning / projectile1 | 3 → 3 | 6 → 6 | 3 |
| core_motion_reasoning / projectile2 | 3 → 3 | 6 → 6 | 3 |
| core_motion_reasoning / projectile3 | 3 → 3 | 6 → 6 | 3 |
| core_motion_reasoning / circle | 3 → 3 | 6 → 6 | 3 |
| core_feasibility / range1 | 1 → 1 | 2 → 2 | 1 |
| core_feasibility / range2 | 1 → 1 | 2 → 2 | 1 |
| core_feasibility / range3 | 1 → 1 | 2 → 2 | 1 |

`comparison.json` contains every removed/rephrased decision option, new one-line reasons, old/new final numerical options and variant-by-variant counts. `option-changes.json` summarises editorial decisions.

## Before / after

Desktop and 390 px phone captures show the same initial question in each version. All images are in `screenshots/`; before captures use the unchanged legacy renderer.

- **components:** [before desktop](screenshots/components-before-desktop.png) · [after desktop](screenshots/components-after-desktop.png) · [before phone](screenshots/components-before-phone.png) · [after phone](screenshots/components-after-phone.png)
- **projectile:** [before desktop](screenshots/projectile-before-desktop.png) · [after desktop](screenshots/projectile-after-desktop.png) · [before phone](screenshots/projectile-before-phone.png) · [after phone](screenshots/projectile-after-phone.png)
- **core_obstacle:** [before desktop](screenshots/core_obstacle-before-desktop.png) · [after desktop](screenshots/core_obstacle-after-desktop.png) · [before phone](screenshots/core_obstacle-before-phone.png) · [after phone](screenshots/core_obstacle-after-phone.png)
- **core_motion_reasoning:** [before desktop](screenshots/core_motion_reasoning-before-desktop.png) · [after desktop](screenshots/core_motion_reasoning-after-desktop.png) · [before phone](screenshots/core_motion_reasoning-before-phone.png) · [after phone](screenshots/core_motion_reasoning-after-phone.png)
- **core_feasibility:** [before desktop](screenshots/core_feasibility-before-desktop.png) · [after desktop](screenshots/core_feasibility-after-desktop.png) · [before phone](screenshots/core_feasibility-before-phone.png) · [after phone](screenshots/core_feasibility-after-phone.png)

[Dark phone](screenshots/dark-after-phone.png) · [Dark desktop](screenshots/dark-after-desktop.png) · [Formula step on a dark phone](screenshots/components-solving-dark-phone.png).

## Data and compatibility

The bank `frontend/notes/data/qb/case-pilot/redesign/phase1-bank.v2.json` adds literal highlight phrases, a physics step plan, optional formula choices/reasons, per-case checked mistakes and step figures. It retains old mathematical trace fields for offline checking; those substitution-choice fields are never displayed. Existing banks/renderers are byte-identical to `2d00557`. New family versions are components v3, projectile v3, obstacle v3, motion reasoning v2 and feasibility v2.

`compile.js` now substitutes these five new versions in the dry-run package: 22 schema-v2 plans plus 102 unchanged schema-v1 plans, 124 total. `--legacy` still packages the original versions. IDs remain family/case/variant based with a new version; subtopic mappings do not change. The unapplied SQL accepts versions 1 and 2 and rejects incomplete v2 payloads. The new DB reader verifies snapshots, admits only permitted statuses, and displays only the 22 converted plans; it explicitly reports the 102 deferred questions. Missing tables stay visible errors. The static review page is the intended Phase 1 entry.

## Verification

See `CHECKS.json`, `validation.json` and `math-audit.json` for exact results. Independent Python recomputes numerical values and decision keys; `trace.py` checks 189 new mathematical traces and rejects wrong-method coincidences. The maths audit checks 252 new rendered expressions. Tests include deliberately altered data, wrong answers inside the 5% band, unit suffixes, wrong signs, near-zero safety, two misses followed by reveal, local progress reopening, all 22 guided flows, mixed DB delivery, and phone/dark layouts. Old relevant Python/Node/browser suites are also run. PostgreSQL/RLS is tested only in isolated PGlite; no live SQL is executed. Importer dry runs are compared byte for byte and by content hashes.

## Boundaries and next phase

Everything remains `in_review` and needs owner review. The 5% practice band is used only where declared in guided data. Browser storage is local practice history, not cross-device records. Answers are supplied to the browser, so this is practice delivery. No exam-difficulty or institute-equivalence claim is added.

**Phase 2 has not started.** After owner approval: convert the remaining families, reuse this contract/checker, then rerun the dry run. Live database loading, deployment and approval remain separate decisions.

**Muse:** 0 calls, 0 input tokens, 0 output tokens, $0.00. No other paid model API calls. Codex billing/usage cannot be measured here and is not reported as zero.
