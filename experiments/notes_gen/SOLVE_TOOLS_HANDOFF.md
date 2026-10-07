# Solve it: handoff (2026-10-07)

Start here to continue. The full history and design reasoning are in `SOLVE_TOOLS_PLAN.md` (parts 1–8); this page is
the short version: what exists, how to run it, what the tests say, and what is next.

## What it is

Students practise numericals (Class 6–12) and theory MCQs as a guided procedure, not just an answer:

1. **Match the givens**: each phrase of the question → a quantity of the chapter ("brought to rest" → v = 0).
2. **Formula board**: the chapter's formulas with symbols coloured green (known), red (wanted), amber (not yet known).
   The student picks a formula with one non-green symbol; it turns green; repeat. Two formulas sharing two unknowns
   are picked as a pair (two time intervals, or one equation per body for pulleys).
3. Units, substitution, working, answer. Wrong options are explained by the slip that produces them.

Theory (assertion–reason, how-many, which-statements, match, pick-one) uses the same tables with verdicts + reasons.

**Principle:** the question's record says only what the question states and why each option is right or wrong.
Code computes every number, derives the answer, and rejects a record that does not reproduce the stored key.

## Where things are

| Piece | File |
|---|---|
| Units (8 kinds incl. angle), exact numbers, trig in degrees, the `formula`/`convert`/`combine` tools | `frontend/notes/math-quantity.js` |
| Formula library (98): shapes `mono`, `lin`, `recip`, `sum`, `expr` (any equation as a string), SYMBOLS, CONSTANTS | `frontend/notes/math-formulas.js` |
| Route-finder (`id@case` pins), two-equation solver (uses `F.residual` for `expr`) | `frontend/notes/math-route.js` |
| x(t) position tool | `frontend/notes/math-motion.js` |
| Record → flow (match, board, stages, slips, key check, stand-in check, twins) | `frontend/notes/solve-build.js` |
| Rendering the flow | `frontend/notes/solve-view.js`, `solve.css`; pages `solve-lab.html`, `solve-practice.html` (`solve-session.js`) |
| Chapter formula banks (18) | `frontend/notes/data/solve/formula_banks.json`, built by `experiments/solve_db/build_banks.js` |
| Lab samples | `frontend/notes/data/solve/samples.json` (+ `numericals_test/add_lab_samples.js`) |
| Generation-time record prompt (switch `SOLVE_RECORDS`, off by default) | `backend/services/solve_records.py`, used by `llm_generation_service.py` |
| Local JSON DB + server (no Supabase writes) | `experiments/solve_db/` (`build_local.js`, `server.py`, `local_db/`) |
| Proposed tables (NOT applied) | `experiments/solve_db/proposed_migration.sql` |

## How to run

```bash
node experiments/notes_gen/formula_check.js
```
```bash
node experiments/notes_gen/solve_check.js
```
```bash
node experiments/solve_db/build_banks.js
```
```bash
node experiments/solve_db/check_generated.js experiments/solve_db/numericals_test/movable_all.json --records experiments/solve_db/numericals_test/records_movable_final.json
```
```bash
python experiments/solve_db/rewrite_records.py <questions.json> <out.json> [question_number ...]
```

- `formula_check`: every rearrangement of every formula solves back (98 formulas, ~600 rearrangements).
- `solve_check`: the lab samples build.
- `check_generated`: records against the engine (checked / words / failed). Muse costs tokens (logged to `backend/token_usage_log.csv`).
- `inspect_board.js <questions> <records> <question_number>`: prints the match and board steps as text.
- Browser: preview `math-lab` (port 8014) → `/notes/solve-lab.html`; `solve-db` (port 8016) serves the practice page.

## Test sets (`experiments/solve_db/numericals_test/`)

| Set | Questions | Records | Result |
|---|---|---|---|
| Class 6–12 general | `all.json` (32 authored + 58 bank) | `records_final.json` | 62 / 90 checked |
| Trigonometry | `trig_all.json` (18 + 36) | `records_trig_final.json` | 38 / 54 (authored 18/18) |
| Pulleys | `pulley_all.json` (8 + 8) | `records_pulley.json` | 13 / 16 (authored 8/8) |
| Movable pulleys, no-number quantities | `movable_all.json` (7 + 3) | `records_movable_final.json` | 10 / 10 |

"Not checked" = written in words (`formula_text`) or rejected. Two older-set failures (planet ratio, m/2m double
incline) pass with their newer records in the movable set.

## Record format, the parts added most recently

- Angles: `{"sym": "th", "value": "30°"}`; `pre` combine to convert "120° with the flow" → 30°.
- Connected bodies: one case per body, `case_word: "body"`, `case_labels`, T/a/g linked with `same_as`, equations pinned
  `"formulas": ["body_up@1", "body_down@2"]`; movable pulley: `body_movable_*`, `body_free_*`, `movable_constraint`.
- No number: `{"sym": "m", "case": 2, "cancels": "m", "times": 2}`; the engine solves with two stand-ins and rejects
  the record if the answer changes.
- Options with two answers or direction words are matched on every quantity in them; the record's distractor list
  decides between same-number options.
- A key that only matches with an unstated g = 10 m/s² builds with g = 10 and carries a warning (an audit finding).

## Findings about the question bank (for the user to decide)

- 6 Laws of Motion "match the columns" MCQs have no columns stored anywhere (no student can answer them).
- 49e827fd / c1b86196: letter column says B (16 m); text and engine say 32 m.
- 06c37f49: the key assumes g = 10 m/s² without stating it.

## Not done / next

1. Options that are formulas (u²/2g, t₁t₂ = 2R/g): check with the same stand-in values.
2. "Does it move at all?" static-friction questions.
3. î/ĵ vector algebra; momentum change of a projectile as a chain.
4. Migration (`proposed_migration.sql`: `question_solve` with `kind`, `solve_attempts`): **needs the user's approval**;
   real DB has only been read so far.
5. main_server endpoints, turning `SOLVE_RECORDS` on in generation, a records backfill for existing bank questions.
