# Exp 2 pre-registration: which checks are reliable? (written 2026-10-13, before any dev or test run)

## Why
- The v3 report's "critic misses real leaks (0/14, 2/6)" is void: those calls had failed with API errors (erratum in
  `v3/REPORT.md`). Whether a model check can detect leaks is open.
- This decides whether leak review can be automated, or must stay construction plus human review of each template.
- Owner instruction (2026-10-13): use Muse Spark 1.3 Contributor, not Gemini. GPT-5.6 Terra is also allowed.

## Corpus (`corpus.py` → `corpus.json`, fixed before running)

| Split | Items | Leak readings | Clean readings |
|---|---|---|---|
| dev | 22 pilot items (hidden + shown readings) + 12 paraphrased leaks (families sigfig, err_prop) | 32 | 24 |
| test | 72 evaluation items (hidden + shown) + 30 paraphrased leaks | 64 | 68 |

**Leak truth.**
- Real items: the agent's labels. The author of v3 wrote them, which is a known bias. They are re-checked against the
  owner's Exp 0 labels where they overlap.
- Paraphrases: true by construction, because the inserted hint states the rule.

## Checks
- **Leak checks**, each run with Muse and DeepSeek-v4-flash:
  - `critic`: the v3 prompt;
  - `extract`: a narrow quote-then-match task, with deterministic verbatim grounding of the quotes;
  - `primed`: a solver told to hold the misconception.
- **Key check** `solve`: a blind solve of the original item, and of a key-swapped copy (key moved to (key+1) mod 4,
  a computed misconception answer for v3 items).
- **Test split only:** GPT-5.6 Terra also runs `critic`, `extract` and `solve`, capped at USD 12.
- Every check fails closed. Errors are counted and reported, never scored as pass.

## Hypotheses and decision rules (test split; Wilson 95% intervals reported)

| | Statement |
|---|---|
| H1 | The v3 critic prompt with a cheap model reaches recall ≥ 0.6 on real hidden-reading leaks (n=15) |
| H2 | `extract` beats `critic` on recall over all leak readings, at a false-positive rate within +0.05 |
| H3 | Terra beats the best cheap model's recall on real leaks by ≥ 0.15 at similar false positives |
| H4 (expected to fail) | `primed` separates leak from clean readings: recall minus false-positive rate ≥ 0.3 |
| H5 | A single cheap blind solver flags ≥ 90% of swapped keys with ≤ 5% false flags on correct keys; the rule "flag if either cheap solver disagrees" is reported too |

**Classification of each check (decided now):**
- **Gate:** recall ≥ 0.80 on real hidden leaks AND on paraphrases, and false-positive rate ≤ 0.10 on clean hidden
  readings.
- **Reviewer aid:** recall ≥ 0.60 and false-positive rate ≤ 0.25.
- **Otherwise:** not used.

**Cost per check:** reported in USD per 100 items from the ledger. Muse prices are from the repo; the others are
reported prices (`ledger/prices.json`).

## Allowed after dev
- One revision per prompt, recorded below with its reason, before the test split is run.
- No changes to the corpus, construct statements, models or thresholds.

## Revisions after dev (recorded 2026-10-13, before any test-split call)

**What the dev run showed** (`runs/dev.json`, `runs/dev.analysis.json`):
- All four leak checks found every dev leak: Muse and DeepSeek, critic and extract.
- False alarms on clean hidden readings were high: Muse critic 4/16, Muse extract 7/16, DeepSeek critic 10/16,
  DeepSeek extract 10/16.
- Reading the quoted evidence, most alarms are not plain checker errors:
  - **Required conventions.** The ambiguous conventions an item must state (order-of-magnitude rounding, trailing zeros
    of integers, tie-breaking in rounding) were inside my T statements. My labels, however, treated stating them as
    legitimate. The checks were never told what an item may state.
  - **Two UM-19 items** (v1, v2fresh) state "checking dimensions alone cannot decide …" in the stem. That arguably IS
    the tested knowledge, and my labels did not code it as LEAK. The ground truth for these is contested; the owner's
    audit may settle it.
  - **UM-16 "using dimensional homogeneity".** This names the method in the request; I count that as allowed.

**Revision (one, applied to both critic and extract):**
- `constructs.py` gains `MAY_STATE` per rule, the allowed conventions and instructions.
- The T statements of UM-05, UM-06 and UM-12 are narrowed so that a stated convention is not tested knowledge.
- Both prompts now receive `MAY_STATE` and are told not to flag it.
- The pre-registered versions are kept as `constructs_v1_prereg.py` and `checks_v1_prereg.py`.

**This is a deviation.** The pre-registration said construct statements would not change. It is disclosed here and
made before the test split was run. `primed` and `solve` are unchanged. Corpus, labels, models and thresholds are
unchanged.

The dev split is re-run with the revision (`runs/dev_r1.json`) for information only. No further revision is allowed
whatever it shows.
