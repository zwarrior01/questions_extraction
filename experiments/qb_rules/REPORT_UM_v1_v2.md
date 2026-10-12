> **Superseded (2026-10-12):** an independent re-review found that the v1-to-v2 improvement reported here does not hold under a fixed rubric, and that most items state the knowledge they test. See `v3/REPORT.md`.

# UM pilot: v1 vs v2 pipeline, quality report (2026-10-12)

Model for generation and LLM judging: `muse-spark-1.3-contributor` (Muse). Terra not run (no `OPENAI_API_KEY`; integration left in `pilot_gen.py`).
Nothing here touches the production bank, the database or the interactive JSON contract. Everything is under `experiments/qb_rules/`.
All items are `draft_unreviewed`. "Ready for human review" is NOT approval and NOT a difficulty claim.

## What is preserved (benchmark)
`out/v1_baseline/` (read-only, SHA-256 in `MANIFEST.json`): 10 original drafts, per-call tokens/seconds/cost, temperature, full system prompt,
rule fields sent, context, the v1 gate report, my v1 review, `pilot_gen_v1.py`, `verify_v1.py`.
Revised outputs are separate files: `UM.v1_edited.json` (the four requested edits), `UM.v1_round2.json` (gate-driven extra edits),
`UM.v2.regen.json`, `UM.v2.regen2.json`, `UM.v2.fresh.json`, `UM.v1_retro_report.json`.

## Four layers, v1 vs v2

| Layer | v1 originals (10) | v2 fresh batch (10) |
|---|---|---|
| **1. Raw generation**: parsed, schema valid | 10/10, 10/10 | 10/10, 10/10 |
| Raw generation cost / time | $0.0138 total, 74 s per item, ~5k completion tokens | $0.0159 generation (+$0.026 judges), ~14k completion tokens per item (spec + distractor table + trace) |
| **2. Automated verification** (deterministic hard gates: schema, options, independent solver, skill proxy, realism, distractor structure) | v1 gates passed 10/10 but could only re-check the model's own `calc`. Re-run through the v2 gates: **4 fail** (UM-06 unrealistic reading, UM-10 unphysical density, UM-16 same exponents in all options, UM-19 unrelated A/R) | **8/10 pass**; UM-01 (spec inconsistent with the stem) and UM-10 (spec scaling) fail |
| **3. Independently checked correctness** | v1: Claude's re-solve 10/10 keys correct. Spec solver (retro): 9/10 (UM-16 fails: options not distinct) | Spec solver confirms key **8/10**; blind LLM solve agrees **10/10**; Claude's manual re-solve **10/10 keys correct** (UM-01, UM-10 confirmed by hand where the solver's spec was wrong) |
| **4. Human-review readiness** (no hard fail, no LLM fail, my own read has no defect) | clean as generated: **3/10** (UM-01, 03, 12). Four requested edits + two gate-driven edits bring the set to 8/10; UM-16 and UM-19 still need regeneration | clean now: **6/10** (UM-03, 06, 12, 09, 19 and UM-16 with a difficulty caveat); 4 need an edit (below) |

Blind solve agreed 10/10 on items that I found defective (UM-05 R=80 cm vs least count 0.1 cm; UM-02 undefined "flow rate"). **A blind solve checks the key, not the item quality.** Do not read its pass rate as quality.

## What the new gates caught that v1 and I missed
- UM-06 original: a 6.245 cm wire "measured with a screw gauge" (outside its range). Deterministic realism gate.
- UM-10 original: density 7.13 g cm^-3 for "recycled plastic". LLM physics validity (I had passed it). Fixed in round 2 with cast zinc (7.1 g cm^-3).
- UM-09 original: option D (0.3) had no coherent mistake behind it. LLM distractor judge. Replaced by the quadrature value 0.54.
- UM-16 original: all four options had the same exponents. Deterministic skill proxy and LLM skill judge.
- UM-19 original: Assertion and Reason about unrelated systems. Deterministic shared-quantities gate.
- Fresh UM-05: reading "80 cm" on a 0.1 cm least-count scale (caught by the second LLM pass, missed by the first: **LLM judges are not repeatable**).
- Fresh UM-10 (frac_error): worst-case corner search differs from the first-order rule by 4%; the stem must name the rule (it does).

## Gate defects found and corrected during this run (disclosed)
1. Scenario-word ban matched generic words (`units`, `significant`, `metre`) → replaced by curated scenario nouns.
2. LLM originality prompt treated "same skill" as "same construct" (always true inside one rule) → now asks only for same situation/objects/numbers.
3. A–R gate demanded a bridging step even when R is not meant to explain A → only required when it is.
4. Classification solver could not handle "exactly 3 quantities + 1 unit" counts → added.
5. Realism: "uncertainty below the default least count" is now a review, not a fail (the stem may state a different least count).
Gates were corrected after I saw the first fresh results, then all fresh/regen drafts were re-run on the SAVED drafts (no regeneration). Treat the v2 numbers as "after gate calibration", not as a blind test.

## Targeted regeneration of the two weak items
| Item | Attempt | Result |
|---|---|---|
| UM-16 | regen 1 (stronger brief) | Answer correct (a=3/2, b=-1/2, c=1); four distinct exponent sets from named slips; coupled M–L system (needs real solving). Passes all gates after calibration; structural-twin flag remains (same 3-factor power-law pattern, unavoidable for this rule). **Candidate.** |
| UM-16 | fresh batch | Answer correct (rho omega^3 D^5) but the system is triangular: LLM and my read put it at L2–L3, **not L4**. |
| UM-19 | regen 1 | Key D correct and relation unambiguous, but the false Assertion can be rejected by recalling l = r·theta without dimensional reasoning; distractor C implausible. **Fail (skill alignment).** |
| UM-19 | regen 2 (feedback brief) | Blind solver picks A, key B: relation between A and R arguable. **Fail (ambiguity).** |
| UM-19 | fresh batch | Torque/work: A and R both true, R explains A through "angle is dimensionless". Passes all gates and my read. **Best candidate**, but it uses the same argument as v1 (two candidate formulas, both homogeneous) in a new system: novelty is limited. |

## Fresh batch, item by item (my independent re-solve)
| Rule | Key correct | Defect / note | Status |
|---|---|---|---|
| UM-01 | yes (C) | solver spec said "all base quantities" while the stem asks 3 quantities + 1 unit: the generator's spec disagreed with its stem | answer OK; spec bug |
| UM-05 | yes (A) | R "80 cm" on a 0.1 cm least-count scale should read 80.0 cm (3 s.f.), which changes the key | **edit needed** |
| UM-02 | yes (C) | "flow rate" undefined (volume vs mass per time) | **edit needed** |
| UM-03 | yes (B) | workshop-units framing resembles v1's shop units (new quantity and numbers); 4 operations vs L2 band | ready for review |
| UM-06 | yes (C) | none; tie pattern 244.5/245.5/246.5 separates half-even from half-up | ready |
| UM-12 | yes (C) | M = 6.0 against threshold 5; 5-step chain, nearer L3 than L2 | ready |
| UM-09 | yes (C) | simple 3-term sum, nearer L2 than L3 | ready |
| UM-10 | yes (B) | Y = 9.98e10 ± 0.59e10 Pa checked by hand; vernier ±0.04 mm with no least count stated | **minor edit**; solver spec scaling gap |
| UM-19 | yes (A) | see above | ready (novelty caveat) |
| UM-16 | yes | triangular system, below L4 | ready with difficulty caveat |

## Limits, stated plainly
- **Semantic originality is not established.** Embeddings need `OPENAI_API_KEY`. The v2 check is structural (construct key, pattern signature, scenario nouns, number reuse, masked tf-idf vs the 536-question bank and the v1 items) plus an LLM judge against the earlier item only. No match is not proof of independence from any publisher bank.
- **LLM judges are same-vendor (Muse), non-deterministic and sometimes wrong** (false "no correct option" on UM-01; missed the UM-05 inconsistency once). They are labelled `trust: llm` and never alone decide approval.
- The "independent" solver is independent of the model's `calc` and prose, but its `spec` comes from the generator; a wrong spec shows up as a failed check (UM-01, UM-10), a spec that is wrong in the same way as the stem would not. Claude's re-solve is the second line, and it is one reviewer.
- Operation counts for the difficulty band are heuristics, not calibrated difficulty. L1–L5 remain provisional design targets.
- n = 10 per condition, one run each, one model. Differences between v1 and v2 are indicative only.
- Muse completion tokens rose about 2.8x per item (the spec, distractor table and trace); cost is still about $0.002 per question for generation.

## Next, before SL/MP (if you agree)
1. Apply the three edits above to fresh UM-05, UM-02, UM-10; fix the UM-01 spec; keep v2 outputs separate.
2. Decide on a cross-vendor blind solver (Gemini and DeepSeek keys exist in `.env`; I did not use them without your say-so).
3. Terra comparison once a key exists: `python v2_run.py fresh` with the provider switched, same gates.
