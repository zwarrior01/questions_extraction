# Pre-registration: v2 vs v3 evaluation on Units and Measurements (frozen 2026-10-12, before any evaluation item exists)

Written and committed before the evaluation batches are generated. Anything decided after seeing evaluation items is
reported as post hoc.

## What is compared

| Arm | Pipeline | Items | Seeds / batches |
|---|---|---|---|
| **v2** | `v2_run.run_gen(ORDER, tag)`, code unchanged since commit 140bcde (Muse writes question, spec and distractors; v2 gates and Muse judges) | 3 new batches x 10 rules = 30 | tags `rep1`, `rep2`, `rep3` |
| **v3** | `run.py eval --per-model 6 --seed0 100000` (code builds problem, answer and distractors; Muse writes the stem; generic, record and cross-vendor checks) | 7 item models x 6 = 42 | seeds 100000-100005 per model, variant drawn by the model |

Same writer model in both arms (`muse-spark-1.3-contributor`), so the comparison isolates the architecture. v3 verifiers
use other vendors (DeepSeek V4 Flash, Gemini 3.6 Flash). Development runs (`runs/dev1.json`, `runs/dev2.json`, seeds
0-1 and 500-502) are excluded from all results.

**Rule overlap.** The primary comparison uses the six topic families both arms cover: dimensional equivalence (UM-02),
unit conversion (UM-03), significant figures (UM-05), absolute uncertainty (UM-09), error propagation (UM-10), power-law
inference (UM-16). v2 items: 18 (rules 02, 03, 05, 09, 10, 16). v3 items: 36 (dim_equiv, unit_sys, sigfig, abs_unc,
err_prop, dim_power), including the variants they tag with neighbouring rules (UM-13, UM-18, UM-11).
**Held-out generalisation:** `dim_const` (UM-14/15), never touched by v1/v2 or by the earlier gate tuning, 6 items.
v2 items on rules 01, 06, 12, 19 (12 items) are adjudicated and reported but are not in the primary comparison.

## Adjudication

- Rubric: `eval/RUBRIC.md` (hash below), unchanged.
- All 72 items are exported to one file in a shuffled order with neutral ids; the reviewer (Claude) labels them in that
  order with the pipeline hidden. **Blinding is partial**: v2 items carry an assumptions list and v3 items do not, so
  the reviewer can often infer the arm. This is a known limitation, not a blind trial.
- v2 is judged both with assumptions hidden and shown; the primary measure uses **hidden** (the reading more
  favourable to v2).
- Every key is re-derived by hand or by an independent calculation.
- An owner review sheet (same items, same order, no labels) is produced so a human can audit a sample.

## Measures

1. **Primary: usable rate** (accept or minor edit) per arm on the six shared families, with Wilson 95% intervals.
2. Per-defect-code rates per arm (KEY, MULTI, INCONS, UNDEF, LEAK, CUE, SKILL, DISTR, REAL, DIFF).
3. **Automated-decision precision**: of the items each pipeline approves without a human (v2: `ready_for_human_review`
   after its own gates; v3: `auto_pass`), the fraction that are usable. And the fraction of unusable items each
   pipeline approves (false approval rate).
4. **Held-out**: usable rate of `dim_const` items.
5. **Seeded-defect recall** of each verification stack on mutated copies of evaluation items: wrong key, leak sentence
   inserted, a given number changed, a duplicate option, a convergence-cue option set, a required convention deleted.
6. Judged difficulty vs target level (exact, within one level).
7. Cost (USD where the price is recorded, tokens otherwise) and time per item and per usable item.
8. Structural diversity: distinct structural signatures, distinct situations.

## Expectations stated in advance (pass / fail is reported either way)

- H1: v3 usable rate on the shared families >= 70% and at least 25 points above v2.
- H2: v3 `auto_pass` precision >= 90%.
- H3: held-out `dim_const` usable rate >= 4 of 6.
- H4: the v3 stack catches >= 80% of each seeded defect type it is designed for; the v2 stack is measured on the same
  types where they apply.
- H5: no KEY defect in v3 (keys are computed by code).

n is small (18 vs 36 on the shared families, 6 held out). Differences under about 25 points are not distinguishable
from noise at this size and will be reported as such.

## Frozen code (SHA-256, first 16 hex)

| File | Hash |
|---|---|
| common.py | 5676fea1c5aa8184 |
| eval/RUBRIC.md | 5ea1e70b4ebb32c3 |
| kb.py | eac3bdb0313a950f |
| llm.py | fd163a6dcb021b0f |
| models/abs_unc.py | 421a60b4df679ee4 |
| models/dim_const.py | 45ab0ccf788e91f7 |
| models/dim_equiv.py | b29621d35b56965e |
| models/dim_power.py | 39d47f22847e632d |
| models/err_prop.py | fc512420ac2a4d1f |
| models/sigfig.py | e8578b621360289a |
| models/unit_sys.py | b21319c12159852f |
| realize.py | 6a5c29d94df63e95 |
| run.py | 804b1b3314dbb10d |
| verify.py | a5308e85236c6227 |
