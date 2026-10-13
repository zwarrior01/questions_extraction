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
