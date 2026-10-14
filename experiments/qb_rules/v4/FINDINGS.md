# Validation experiments: running findings log (from 2026-10-13)

**Labels:**
- **[Measured]**: a number from a run or file in this repository (named).
- **[Hypothesis]**: plausible and untested.
- **[Agent judgement]**: my opinion as the agent who built v3. It is not independent.

Owner reviews are pending unless stated.

## Corrections to earlier documents

1. **[Measured] The critic-on-pilot leak figures were API errors.**
   - In `v3/runs/critic_on_pilot.json`, 15 of 23 hidden-reading calls and 23 of 23 shown-reading calls returned
     HTTP 429. These were scored as "no leak".
   - The "0/14" and "2/6" figures in `v3/REPORT.md` and the assessment are void (errata committed in 9d5b7c8).
   - v3's `decide()` is fail-open on critic errors. No errors occurred in the v3 eval run, so its results stand. New
     code fails closed.
2. **[Measured] The assessment's inventory missed existing reusable machinery.** It listed three generation systems.
   The repository also has:
   - a JavaScript solve-tools stack: a 98-formula library, a route finder, a two-equation solver and a guided flow
     (`frontend/notes/math-*.js`, `solve-build.js`, formula banks for 18 chapters);
   - figure tools, including `free_body` and `vector_diagram` (`figures-phys.js`).

   These matter for Laws of Motion and for the "engine" layer. The onboarding agent was told to inventory them.

## Measurement infrastructure

- `measure.py` and `ledger/ledger.jsonl` record three kinds of cost, which are never summed together:
  - AI calls, priced per model;
  - agent tokens per phase, deduplicated from session transcripts;
  - owner minutes, from the timers on the review sheets.
- Prices: Muse and Luna come from the repository. DeepSeek, Terra and Opus are third-party reported prices, marked
  `reported` in `ledger/prices.json`. Gemini is not used, at the owner's instruction.
- **[Measured] Agent effort before this phase** (from the transcript, API-equivalent at reported Opus prices):

  | Phase | Turns | Output tokens | Cache reads | Approx. cost |
  |---|---|---|---|---|
  | v3 build and evaluation | 146 | 281k | 47.7M | $19.0 |
  | Architecture assessment | 11 | 39k | 0.77M | $1.6 |

## Generator diversity ceiling (Exp 1 side-measurement)

- **[Measured]** (`exp1_templates/signature_space.json`, 2,000 seeds per generator, no model calls). Each v3
  generator saturates in structurally distinct questions (v3 "signatures") within 200–1,000 seeds:

  | Generator | Signatures | Distinct numeric instances |
  |---|---|---|
  | dim_equiv | 4 | 1,989 |
  | abs_unc | 6 | 1,295 |
  | sigfig | 7 | 1,997 |
  | dim_power | 26 | 510 |
  | err_prop | 39 | 1,375 |
  | unit_sys | 42 | 1,770 |
  | dim_const | 75 | 1,328 |

- **[Measured]** v3's signature is defined inconsistently across generators. For dim_equiv it is only the variant,
  even though the quantity pairs vary. A principled structural measure (the solution-graph shape) is still needed.
- **[Agent judgement]** Beyond these ceilings a generator produces new numbers, not new questions. Bank targets
  should be set per distinct structure.

## Exp 1: reusable wording templates vs per-item wording (err_prop, unit_sys, sigfig)

Design: `exp1_templates/templates.py`.
- 12 question structures (signatures) were sampled with a fixed seed, 4 per generator.
- Muse drafted 3 templates per structure in one call. Each template was checked on 6 instances of its structure.
- 36 new problems (seeds 200000+) were worded both ways: **A** per-item Muse (as in v3), **B** a checked template
  filled by code.

**[Measured] Cost and speed** (`ledger/ledger.jsonl`, exp1):

| | Muse calls | Cost | Time | Output tokens |
|---|---|---|---|---|
| Templates (12 structures) | 17, including one experimenter redo and one retry | $0.021 ($0.0017 per structure) | ~62 s per call | 5,000–7,000 per call |
| Per-item wording (A) | 36 (one per item, no retries) | $0.022 ($0.0006 per item) | 29 s per item | ~2,800 per item, mostly hidden reasoning |
| Template fill (B) | 0 | $0 | ~0 s | 0 |

**[Measured] Template survival:**
- After the deterministic checks, 34 of 39 drafted templates pass, on 6 instances each.
- One structure needed a retry with the failure reason.
- Arm B items: 36/36 pass every check on unseen instances.
- Arm A items: 35/36 pass. One has "The the torque", which the new doubled-article check would catch.

**[Measured] Surface diversity within a structure** (`runs/surface_diversity.json`, 3 items per structure):

| Arm | Mean word-pair overlap between items | Distinct wordings |
|---|---|---|
| A, per item | 0.59 | 36/36 |
| B, templates | 0.45 (more varied) | 34/36 |

The template prompt asks for three structurally different phrasings. Per-item writing converges on similar sentences.

**[Agent judgement, partly blind] Wording quality** (`review/agent_item_labels.json`, 72 items labelled from a shuffled
list without arm labels):

| Arm | Accept | Minor edit | Total usable |
|---|---|---|---|
| A, per item | 26 | 10 | 36/36 |
| B, templates | 25 | 11 | 36/36 |

- No leaks in either arm.
- One A item added an unrequested fact that hints at the rule.
- Most minor edits in BOTH arms come from v3's slot design, not from the writer:
  - `{system}` renders as a clause list ("the unit of mass is 100 g; …"), so "defined by {system}" is ungrammatical;
  - `{given}` ends with "in the new system", which doubles with the template's own phrase;
  - a stem that begins with a slot is not capitalised (also in v3's per-item path).

**Experimenter errors, found by reading the templates before any review:**
- My first `{context}` slot for unit_sys duplicated the `{quantity}` slot. Those templates were kept on disk as
  `runs/templates.v1_context_slot.json` and redrafted; the unit_sys calls were spent twice.
- My first doubled-word check was too broad. It was fixed before use.

**[Agent judgement] What this suggests:**
- Template wording matched per-item wording on quality and was at least as varied within a structure.
- It costs nothing at run time, and makes the text reviewable once per template instead of once per item.
- The quality ceiling for both arms is set by slot design. Slots should be grammatical noun phrases with a declared
  role. That is a design rule for every new generator.
- Structural diversity comes only from the generator. Neither arm changes it.
- **Pending:** your review of the 34 templates (`review/templates_sheet.html`) and of 16 blind items
  (`review/items_sheet.html`). Your template review time is the key cost measurement.

## Calculation-engine coverage vs question-design coverage of the 68 rules (independent agent audit)

Method: a fresh subagent that did not build v3 and was not told my earlier "~7 engines cover 66/68" estimate. It scored
every rule on both axes separately, ran probes for 49 of 68 scores, and wrote `coverage_audit/coverage_68.{json,md}`
and `scratch/`. Cost: 63 turns, 8.4M cache reads, about 257k total tokens (harness count), 17.6 minutes.

**[Measured, by the audit's own probes; scores are the audit agent's judgement]**

| Axis | Score | Count |
|---|---|---|
| Engine | exists | 39 |
| | small extension | 23 |
| | new | 5 |
| | not computable | 1 (MP-26) |
| Design | exists (a working item model) | 19 (10 UM v3, 9 MP template families) |
| | configurable | 38 (33 if graph stimuli are required) |
| | new design | 9 (14 strict) |
| | hard | 2 (MP-12 pursuit; MP-26 assertion–reason) |

Design coverage by chapter:

| Chapter | exists | configurable | new design | hard |
|---|---|---|---|---|
| Units and Measurements | 10 | 7 | 3 | 0 |
| Motion in a Straight Line | 0 | 17 | 5 | 0 |
| Motion in a Plane | 9 | 14 | 1 | 2 |

**What this changes in my assessment:**
1. **"~7 engines" was right as a grouping but wrong as a claim about reusable code.** Only dimension algebra
   (`v3/kb.py`) is a real shared engine today. The JS vector formulas are tied to one quantity each (velocity-only,
   length-only). The route-finder solves only linear simultaneous systems. The calculus tool handles cubics only, with
   no integration and no CAS installed. Measurement numerics are re-implemented inside each v3 model.
2. **Engine coverage (39 exist, 62 exist or small) is much higher than design coverage (19 exist).** Computing the
   answer is not the bottleneck. The bottleneck is turning a computable answer into a question that tests the skill.
3. **Cross-cutting design gaps:**
   - graph or figure as the question stimulus;
   - a verified statement or proposition archetype;
   - a quantity-generic vector module;
   - a Python-to-JS bridge. The engines are in JS, while the distractor, cue and leak machinery is in Python.
4. **[Agent check of one audit claim]** The audit reported an "angle quadrant bug". I re-ran the probe: it repurposes
   the elevation-angle formula `height_distance` with a negative distance. That is not a defect in an existing vector
   function. The accurate finding is that **no quadrant-aware angle-from-components tool exists**.

## Exp 3 Stage 1: Laws of Motion onboarding by a fresh agent (stopped at Gate 1)

Method: a fresh subagent followed `exp3_lom/ONBOARDING_PROTOCOL.md`. It made no model calls and read no stored
question text. Deliverables are in `exp3_lom/stage1/`; its log is `exp3_lom/EFFORT.md`. Cost: 90 turns, 15.8M cache
reads, about 322k total tokens (harness count), 23.4 minutes.

**[Measured, by the agent's probes; scores are the agent's judgement]**
- **Construct map:** 38 skills and 153 misconceptions. 131 misconceptions have a computable error operator; 22 are
  non-computable.
- **Engine coverage:** full 11, partial 15, none 12.
- **Design coverage:** full 27, partial 11, none 0. "Full" is defined permissively, as key and intermediates exist with
  only one-line operators to write. Under a strict reading most become partial.
- 30 of 38 scores were verified by running code. All existing test suites pass.

**Real defects it found in existing (non-production-path) code, which I re-checked:**
- **Route-finder sign error.** `solve-build`'s route-finder, with no formula list pinned, solved a block-sliding-to-rest
  record as -16.32 m; the hand answer is 16 m, and pinning the formulas gives 16 m. **[Confirmed by re-running
  `stage1/scratch/probe_chain.js`.]** This matters for the production solve-record trial (`SOLVE_RECORDS`, off by
  default) whenever a record omits `formulas`.
- **Figure labels leak.** Figure SVGs carry the tool title as `aria-label`. For `lift_scale`, `incline_tilt`,
  `banked_road` and `impulse_catch` that title states the tested formula. **[Confirmed by re-running
  `probe_leak_aria.js`.]** This is harmless in notes but a leak if a figure is used in a question.
- **Assertion–reason record.** Built with misnamed verdict fields, it came out `ok: true` with the wrong key. (Not yet
  re-checked by me.)

**Plan forecast** (`stage1/plan.md`):
- 17 item models.
- Reuse-based: 53%, or 41% under a strict count. The Go threshold is 50%, so this is borderline and must be measured
  in Stage 2.
- New general engines: friction decision; 2-D equilibrium; momentum bookkeeping; accelerating frame; piecewise-graph
  area. New archetypes: proposition bank; free-body-diagram choice; figure in item.
- Estimated owner time for Stage 2: 3.5–4.5 h.

**Gate 1 is pending.** The sheet is `exp3_lom/gate1/gate1_sheet.html`, with 38 cards. The owner also has four
decisions before Stage 2 (`plan.md` §0):
1. Keep new physics in Python rather than editing the production JS formula library.
2. Text-only items, plus a free-body-diagram pilot.
3. Verifier models without Gemini.
4. Syllabus edges: LOM-08, 32, 37, 38.

## Exp 2: which checks are reliable? (pre-registered, `exp2_verification/PREREG.md`)

**Models:** Muse Spark 1.3 Contributor; DeepSeek-v4-flash; GPT-5.6 Terra (test split only). No Gemini.

**Deviation 1** (disclosed in PREREG before the test run). After dev, `MAY_STATE` conventions were added to the
construct statements, and three T statements were narrowed (UM-05, 06, 12).

**Deviation 2** (operational). DeepSeek's account ran out of credit during the test run (HTTP 402). Fail-closed
handling recorded 303 checks as errors, none as passes. DeepSeek results cover only about 46% of test readings, a random
subset because jobs were shuffled. Muse and Terra are complete.

**[Measured] Key check: blind solve, test split.**
- Muse alone flagged 72/72 items whose key had been swapped to a computed misconception answer, and 0/72 correct keys.
  Terra gave the same result.
- In other words, Muse solved all 72 L2–L3 Units and Measurements items correctly.
- H5 is met.
- Cost: Muse $0.02 per 100 items (9 s each); Terra $0.17 per 100 (2 s each).
- **Not tested:** L4–L5 items, multi-step mechanics, items with figures.

**[Measured] Leak checks, test split** (`runs/test.analysis.json`). "Real" leaks are agent-labelled; paraphrases are
leaks by construction (but see the caveat below).

| Check | Real leaks, hidden reading (n=15) | Paraphrased leaks (n=30) | False alarms, clean hidden (n=57) | Cost per 100 |
|---|---|---|---|---|
| Muse critic | 12/15 = 0.80 | 20/30 = 0.67 | 2/57 = 0.04 | $0.05 |
| Muse extract | 13/15 = 0.87 | 19/30 = 0.63 | 5/57 = 0.09 | $0.07 |
| Terra critic | 10/15 = 0.67 | 26/30 = 0.87 | 1/57 = 0.02 | $0.31 |
| Terra extract | 13/15 = 0.87 | 18/30 = 0.60 | 7/57 = 0.12 | $0.59 |
| Muse primed solver | 13/15 | 27/30 | 20/57 = 0.35 | $0.08 |

Wilson 95% intervals are in the analysis file. With n=15 they are wide: about ±0.2.

**Pre-registered outcomes:**
- **No leak check qualifies as a gate.** Paraphrase recall is below 0.80 for every check except Terra critic, and Terra
  critic misses on real leaks.
- **Reviewer aids:** Muse critic, Muse extract, Terra critic and Terra extract.
- **H1 met.** A cheap critic catches real leaks: Muse 0.80.
- **H2 not supported.** Extract and critic are about equal.
- **H3 not supported.** The stronger model is not better on real leaks.
- **H4.** The primed solver separates leak from clean on recall-minus-FP, but its 35% false-alarm rate makes it
  unusable.
- **H5 met.**

**Caveats that matter:**
- **The paraphrase "truth by construction" is partly wrong.**
  - All 6 dim_equiv hints state the definition of equal dimensions, not the tested formulas.
  - 2 dim_const hints describe the other rule (UM-14 vs UM-15).
  - Excluding those 8 (post hoc, exploratory), Muse critic OR extract finds 20/22 paraphrases.
- **The 2 dim_power paraphrase misses** ("equate the powers of M, L, T") look like my `MAY_STATE` revision being too
  permissive for UM-16. That is an error in the construct card, not the checker.
- **Clean shown-reading false alarms are high** (36–64%) on v2 items, whose assumption lists contain many conventions.
  My labels may be lenient there.
- **All real-leak truth is my labelling.** The owner's Exp 0 audit covers 26 of these items.

**What this changes** [agent judgement]:
- The earlier conclusion "LLM critics cannot detect leaks" rested on void data and is withdrawn.
- Given a precise construct card (tested knowledge plus allowed conventions), a cheap Muse critic finds most real
  leaks at a low false-alarm rate. It is still not reliable enough to replace construction plus template review. Use it
  as a pre-screen on templates and new item models, and as a sampling filter at scale.
- The construct card turned out to be the decisive input: both the dev false alarms and the dim_power misses were card
  errors. This is the document the owner approves at Gate 1.
- A stronger model is not justified for leak or key checks on this material. It may be justified for L4–L5 key
  checks; that is untested.

## Costs recorded so far (`ledger/ledger.jsonl`; reported prices are unverified)

**AI calls in experiment code: $2.49.**

| Item | Calls | Cost |
|---|---|---|
| Exp 1, Muse | 53 | $0.04 |
| Exp 2, Muse | 876 | $0.51 |
| Exp 2, DeepSeek | 574 successful | $0.49 |
| Exp 2, Terra | 408 | $1.44 |

**Agent work** (Claude Opus 5.5, API-equivalent at reported prices; the subscription billing may differ):

| Work | Turns | Output tokens | Cache reads | Approx. cost | Notes |
|---|---|---|---|---|---|
| Main agent, this validation session | 115 | 137k | 27.1M | $10.2 | |
| Coverage audit subagent | | | 8.4M | about $3.8 | 257k total tokens; 17.6 min |
| Laws of Motion Stage 1 subagent | | | 15.8M | about $5.8 | 322k total tokens; 23.4 min |

**Owner review time: 0 so far.** Four sheets are pending, each with its own timer.

## Stage 1 revision after Astra's review (2026-10-14): `exp3_lom/stage1_r2/`

Point-by-point answers are in `stage1_r2/ASTRA_RESPONSE.md`. The original Stage 1 files and the first Gate 1 sheet
(`exp3_lom/gate1/`) are kept unchanged; that sheet is **superseded** by `stage1_r2/gate1/`.

**[Measured] Astra's findings:**
- All seven physics findings confirmed and corrected.
- I found 10 more cards needing conditions. One was a scenario error: a bead on a smooth rotating rod cannot move
  in a circle.
- 26 recorded changes in 19 skills (`CHANGES.md`).
- All five failure modes reproduced (`evidence/failure_modes/`). One of them is in my own Exp 2 extract check, which
  makes Exp 2's extract figures lower bounds.
- The missing probes were caused by `.gitignore` line 36 (`scratch/`). All 22 are preserved and re-run.

**[Measured] Misconception specifications:**
- 155 classified: 87 beliefs, 55 procedural errors, 13 slips.
- By form: 113 values, 16 choices, 19 statements, 7 diagrams.
- 109 of the 113 value-type wrong answers are executable. Each passes a hand-worked check and a deterministic
  2,000-sample sweep (`evidence/outputs/operators_report.json`).
- The sweep found:
  - 2 operators that can never be distractors;
  - 1 set of 4 beliefs that give identical answers (merged);
  - 18 operators that come within 5% of the key in at least 10% of valid situations. These are now parameter
    conditions.

**[Measured] Coverage:**
- All 38 skills assigned: Stage 2 18, Stage 3 13, deferred 3, owner decision 4.
- No LoM skill is "implemented and already used for questions" in any dimension.
- Calculation support: 11 implemented but unused, 15 extension, 10 new, 2 conceptual.

**[Agent judgement] Stage 2 plan** (`STAGE2_PLAN.md`):
- Five capabilities: K1 existing; new K2 vectors and forces, K3 friction decisions, K7 statement bank, K8
  free-body diagrams, K9 graphs.
- Reuse measured on five dimensions from code.
- A transfer test: each new capability must work in another chapter with no code change.
- An anti-template guard: more than 40% local code means chapter-specific.
- Go/stop criteria, including an owner budget of at most 4 h, with a stop above 6 h.
- K3 cannot be transfer-tested with the chapters built so far.

**[Measured] Cost of this revision** (ledger row `exp3/stage1_revision`): 37 agent turns, 120k output tokens, 17.0M cache reads, about $7.1 API-equivalent, 19 minutes. No model calls were made.
