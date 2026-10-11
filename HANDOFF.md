# Handover: explanation and learning tools, guided "Solve with me" prototype (2026-10-09)

Checkout: `/home/san/projects/questions_extraction` on the VPS, branch `main`, pushed to `origin`
(github.com/zwarrior01/questions_extraction) on 2026-10-09. **Nothing here is deployed.** Production
(`/home/san/apps/questions_extraction`, systemd `questions_extraction.service`, port 8001, behind Caddy at
load.sadhanapath.online) is on **`ee965bf`** and was not changed. No database content was written.
**Do not deploy unless the owner asks.**

## Question-bank pilot, Phase A (2026-10-09, local preview only, not committed yet)

Template-generated practice for **Class 11 Physics, Ch 3 Motion in a Plane**: two templates, 30 checked instances,
a student activity with guided and fresh-question modes, and a notes preview behind a switch. **Local preview only:**
no migration applied, no database record or production note changed, no deploy, no model called. The existing
`questions` table is untouched. Everything is `in_review` until the owner reviews it.

**Try it** (preview server below, then from your computer `ssh -N -L 8014:127.0.0.1:8014 san@161.97.134.224`):

- Pilot page, both families, attempts table and export: http://localhost:8014/notes/qb-pilot.html
- Review sheet, every instance with answer, steps, distractors, assumptions and checks:
  http://localhost:8014/notes/data/qb/review/review-sheet.html
- In the notes (pilot on): http://localhost:8014/notes/notes-qb.html?chapter=qb-0c443508&topic=3.9&src=files&qb=1
  and `&topic=3.10`. Without `&qb=1` the same page is the real notes (pilot blocks hidden).

| File | Role |
|---|---|
| `frontend/notes/data/qb/templates/phys11.mip.proj_level.v1.json` | **PROJ-LEVEL** (numerical): projectile launched and landing at the same level. Variants `find_T` (time of flight: convert if km/h → u_y → T) and `find_R` (range: convert → u_x, u_y → T → R), each its own path; a time-of-flight question never computes the range. Contexts: football (g = 10, m/s or km/h) and lawn sprinkler (g = 9.8), each with its own speed range and plausibility limits. Angles are given only as exact sin/cos pairs (3-4-5, 7-24-25), no degree value, so no rounded ratio is mixed with an exact angle; g and "two decimal places" are stated. Up is positive: v_y and a_y are signed, the answers are magnitudes. |
| `frontend/notes/data/qb/templates/phys11.mip.va_dir.v1.json` | **VA-DIR** (conceptual): direction of v and a at a point P, the angle between them, and what the speed does. Variants `projectile` (P on the way up, at the top, on the way down; never a vertical launch, so v at the top is horizontal, not zero) and `ucm`. Options are generated from authored directions; a rule decides which is right; each wrong option has misconception feedback. The speed options separate "not changing at this instant" (top of a projectile) from "constant throughout" (circle). |
| `frontend/notes/qb-core.js` | Template validation (fixed keys; calculation only through named formulas or the guided engine's product/sum/convert; changes only "set"; **no expressions**), seeded generation, instance checks (dimensions, signs, context limits, rounding margin, distinct/plausible distractors, one correct option, no unfilled text, only givens in the question, the unknown never in the question or early hints, assumptions stated, own solving path, figure agrees with the stated motion), the answer judge, fresh-question choice, SVG figures. Numbers come from `QXGuided.compute`/`runChain`. |
| `frontend/notes/solve-guided.js` | One additive change: a `convert` local step in `runChain` (72 km/h → 20 m/s, exact). Existing plans do not use it; the guided checks still pass (98/98, 96/96). |
| `frontend/notes/qb-solve.js`, `qb-solve.css` | The activity. **Guided:** the variant's steps; relation/direction choices, then values; hints and a worked step only on request, each counted. **Fresh question:** only the final answer(s), nothing else on screen; the first complete answer before any help is recorded as the independent attempt; help only on request, after which the attempt counts as assisted. A matched wrong value is "a possible mistake … may not be what you did", stated plainly only when the student's own earlier choice of relation confirms it. Records (localStorage `qxqb.v1.*`): one per attempt with exact instance id, template id and version, variant, context, seed; guided and check apart; `from_record` links a check to the guided attempt before it; `llm_calls`/`llm_tokens` per attempt (0). Reopening continues the same attempt on the same instance. |
| `frontend/notes/qb-pilot.html` | Entry page: both families, every instance (guided or fresh), attempts table, JSON export, clear. Re-validates each template and re-checks each instance on load and leaves out anything that fails. |
| `frontend/notes/notes-qb.html`, `qb-notes.js`, `data/chapters/qb-0c443508/` | Notes preview: `index.html` plus the pilot scripts; fixture = real §3.9 and §3.10 plus four `qb_practice` blocks (time of flight, range, projectile point, circle point). Pilot shows only with `?qb=1`; off, or if anything fails to load or validate, the blocks are hidden and the page reads as the real notes. Real notes unchanged. |
| `frontend/notes/data/qb/instances/*.json`, `review/review-sheet.html` | The pools (20 numerical: 10 + 10; 10 conceptual: 5 + 5) with each instance's checks, the seeds the checks rejected (by reason), the hand-worked cases, and the review sheet. Built by `experiments/qb/build_pool.js`; `--check` confirms a rebuild is byte-identical. |
| `experiments/qb/reference.py` | **Independent reference** (plain Python, no shared code): exact fractions and closed forms (T = 2u sinθ/g, R = 2u² sinθ cosθ/g) for answers, every step value, each named wrong answer and the accepted rounded-time alternative; finite differences of position for the directions and the speed behaviour. Also recomputes the templates' hand-worked cases (5 + 4). |
| `experiments/qb/metrics.py`, `review_log.json`, `authoring_log.json` | Measures from exported attempts, kept in their own units: authoring (model tokens, human minutes), runtime (model calls and tokens per attempt), review (minutes, decisions), content checks, guided outcomes and hint dependence, fresh-question first-attempt success (apart from assisted completion) and after each kind of guided attempt, recognised vs unrecognised wrong entries. Authoring tokens for these two templates are recorded as **not measured** (written in an interactive session). |
| `experiments/qb/proposed_migration.sql` | **Not applied.** `qb_templates`, `qb_instances`, `qb_attempts`, `qb_review_log`, `qb_authoring_log`: constraints (original provenance only, reviewed before approved, approved content immutable by trigger, approved instance needs approved template and reference agreement, guided/check outcome rules), indexes, RLS (anon nothing; signed-in students read approved content and their own attempts; writes only by the service role). Lists what depends on the main server (D1–D4). |
| `experiments/qb/notes_attempts_rls_DRAFT.sql` | **Not applied.** Draft fix for the anonymous access below, with the auth model as far as this repo shows it, read-only queries to run first, main-server conditions, verification and rollback. |

Checks (2026-10-09): Node 50/50 (13 new, `qb_core.test.js`: validation incl. broken templates, byte-identical
regeneration, own solving paths, stated g/precision/exact ratios, distractor equal to the answer caught (sin↔cos in
the range), wrong sign / early-revealed answer / implausible context caught, wrong option and backwards figure
caught, judge, fresh checks, figures); pytest notes_gen 109 (6 new, the reference incl. tampered copies);
`reference.py` 30/30 instances and 9/9 hand cases; `qb_browser_check.py` 38/38 (1280/820/390 px; slips, confirmed
slip, hints, fresh check without help, help-first, retry, conceptual top-of-path, reopening, notes off = real notes
except the fixture's missing "← 3.8" link, notes on, broken template → hidden, no writes or API/database requests);
existing: guided 98/98 and 96/96, notes 51/51, formula/solve/atoms (1948)/ch1 (444)/orbital (51), figure banks 322
with 0 errors, backend offline 196.

```bash
node experiments/qb/build_pool.js            # rebuild pools + review sheet (runs reference.py)
node experiments/qb/build_pool.js --check    # reproducibility
python3 experiments/qb/reference.py
LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu \
  .venv/bin/python experiments/notes_gen/tests/qb_browser_check.py http://127.0.0.1:8014 [--shots <dir>] [--export <records.json>]
python3 experiments/qb/metrics.py <exported records.json>
```

**Answer checking, v2 (practice tolerance, guided practice only).** `phys11.mip.proj_level` is now served at **v2**
(v1 template and pool stay on disk as committed; v1 attempts in a browser no longer open). The only change: a
**5% practice tolerance on the time-of-flight and range steps in guided practice** (a pilot choice, not an
educational standard). None for unit conversions, component steps, relationship choices, MCQs or fresh questions.
`judgeNumber(part, input, {mode, carried})` returns `correct | close | retry` (or `invalid` for a step with no policy,
instead of crashing), checking in this order: units (wrong kind → retry); the declared rule (exact, or stated
decimal places by half-up rounding: 100.005 is **not** correct for 100.00, but can be close); a named mistake (also
when nearer to it than to the answer and within the tolerance of it) → retry, worded as a possible explanation; sign
→ retry; the right relation on the student's own earlier close value → close ("carried"); fewer decimal places than
asked → close only within the tolerance; within the tolerance → close; else retry. Percentage =
|student − expected| / |expected| × 100; near zero a step must declare an absolute tolerance. The page says "Close
enough to continue. The expected answer is 0.86 s; yours differs by 3.2%. … We'll use T = 0.86 s from here", shows
corrected values in "Values so far", and never reveals a hint by itself. Records keep `results`, `close`,
`close_reason`, `close_pct` per part beside hints/worked; attempts add `close_parts` and
`exact_independent_success` (no help and no close answers). Parsing: `1,000`, `1,00,000`, `12,345.6` read as grouped,
`2,45` as a decimal comma, a leading `+` accepted. Real case kept out: with sin θ = 0.28, using u instead of u cos θ
for the range is 4.17% off and is still "needs another attempt" (2 instances).

Pilot limitations: one chapter, two templates, 30 instances; nobody has reviewed them yet (`review_log.json` is
empty). No height or inverse (find u) variants yet. The judge recognises listed mistakes only; anything else is
"not recognised" and logged (no model fallback). Answers are in the instance files the browser loads (fine for
practice, not for tests). Attempts live in one browser until Phase B. Conceptual guided outcome "independent" allows
wrong choices before the right one (no hints); the per-part `first_try` field keeps that apart. Checked in headless
Chromium only.

### Exemplar: what exists and what the coverage claims rest on (for the owner)

- `chapters.exemplar_questions` / `exemplar_answers` hold **PDF links** (Google Drive), not questions. Extraction
  (`backend/services/exemplar_service.py` v1 Gemini, `exemplar_v2.py` Muse, `exemplar_conversion.py`) stages items in
  `staged_questions` and promotes them into `questions` with `batch = 'exemplar'`.
- Seen read-only with the anon key: 6 chapters have a link; in physics only **Motion in a Plane**; **Laws of Motion has
  none**. 112 promoted rows: 63 The Living World, 49 Motion in a Plane. Provenance: `sources` = `{type:
  "open_source_qa", title: "NCERT Exemplar …", url}`, `verification_data.source_kind`, `source_question_number` on 87
  rows; no licence or permission field.
- The pilot's coverage claims rest on the **syllabus section titles and this repo's taxonomy and notes**, plus Exemplar
  **metadata counts** (question type × subtopic). No Exemplar text was read or used. Metadata counts do not show
  difficulty alignment; that would need a person reading the Exemplar under an established permission basis.

### Provenance-review issue (owner's decision; nothing was changed)

**75 rows in `questions` have `verification_data.source_kind = 'ncert_exemplar_converted'`** (LLM-rewritten versions
of Exemplar items, `is_ai_generated = true`), and 11 more `ncert_exemplar` rows are marked `is_ai_generated = true`.
Both extraction pipelines sent full Exemplar pages to external models (Gemini, Muse). The permission basis for that
bulk processing, and for serving the converted items, has not been established. The `sources` label
`open_source_qa` does not record a licence. Review these rows' provenance before relying on them; this work did not
modify, delete or relabel them, and the pilot does not use them.

### Anonymous read access to `notes_attempts` (owner's decision)

With the public anon key only, a count request (`HEAD /rest/v1/notes_attempts?select=id`, `Prefer: count=exact`)
returned `200` and `Content-Range 0-77/78`: an anonymous SELECT matches all 78 student rows. No row content was
fetched. Writes were not tested. The anon API schema also lists `rpc/exec_read_only_sql` (not called; review it). Nothing
in this repo reads `notes_attempts` directly (the page goes through the main server), so the fix in
`experiments/qb/notes_attempts_rls_DRAFT.sql` should not affect the notes page, but it depends on how the main server
connects. Other student tables were not checked; the page's `fetchLive` reads `submissions`, `students` etc. with the
anon key when no `accessToken` is posted (`notes.js` ~1799), which suggests the same exposure class.

## Question-bank expansion: Motion in a Plane families (2026-10-09, branch `pilot/qb-motion-in-a-plane`)

Local preview only; nothing deployed, no migration applied, the `questions` table and production notes untouched.
Every template and instance is `in_review` (Claude review is not owner approval). Commits: `b772d4e` (coverage map,
generic schema, vectors), `6336427` (relative velocity, first Muse batch), `1e64b03` (projectile from a height,
comparing launches), `774e810` (circular motion, spot-the-error, text-rule fixes).

- **Docs:** `experiments/qb/COVERAGE.md` (sources, taxonomy gaps, coverage map with levels and reasons, status),
  `experiments/qb/BENCHMARK.md` (Exemplar pattern comparison; what was not accessible), `experiments/qb/CHECKPOINT.md`.
- **Served:** 8 families, 82 instances (2–4 per variant for the new families): PROJ-LEVEL v2 (20), VA-DIR (10),
  VEC-COMP (8), VEC-RESULTANT (8), REL-VEL (12), PROJ-HEIGHT (8), PROJ-COMPARE (4), UCM-NUM (12, incl. 4
  spot-the-error). The projectile v1 template and pool stay on disk as committed, not served.
- **Engine:** `frontend/notes/qb-generic.js`, schema `qx-qb-template/v2`, used by every new family: parameters (numbers
  or chosen options), contexts with limits labelled physical / context / teaching, the guided engine's calculation
  steps (product with whole-number powers was added to `solve-guided.js`, additive), rule-checked choices (truth from
  the calculation, never typed by hand; multiple-correct), alternative solution paths checked against the answer,
  seeded option shuffling, `spot_error` variants, code-defined figures (vectors, river). Pool guards: no repeats,
  contexts and answers spread, subtopic ids must exist in the chapter manifest.
- **Checks:** per instance (dimensions, signs, limits by kind, rounding, distractors, the unknown never revealed early,
  text and TeX placement, choices, tolerance policy, alternative paths, figure agreement, error lines) and an
  independent Python reference for every family (`experiments/qb/reference.py`; 102 instances, i.e. the 82 served plus the 20 in the retired projectile v1 pool, and 33 hand-worked cases agree).
  Tests: `experiments/notes_gen/tests/qb_generic.test.js` (17), plus the earlier qb tests.
- **Muse (authoring wording only):** `experiments/qb/muse_draft.py` sends an abstract skeleton (our own specification;
  never source questions, student data or credentials) and merges back only the "TODO" wording fields. 5 calls,
  19,735 input / 46,785 output tokens, about 300 s, about USD 0.011 at the project's recorded price (0.10 / 0.20 per
  million; not verified). Every draft was read and reviewed: 28 fields changed or added across 5 drafts (26 edited, 2 statements added)
  (`experiments/qb/muse/*.review.json`); two of the changes removed hints that gave the answer away (Claude's own
  skeleton notes were too leading). Muse uses its own API key and account, not Claude's allowance; its balance is not
  visible here.
- **Preview:** `qb-pilot.html` lists every served family (Guided / Fresh question); review sheet
  `notes/data/qb/review/review-sheet.html`; notes preview `notes-qb.html?chapter=qb-0c443508&topic=3.9&src=files&qb=1`
  (only the earlier PROJ-LEVEL and VA-DIR blocks are in the notes fixture so far).
- **Limitations:** no official past papers or institute samples were reviewable (403 / not located), so no difficulty
  claim; Exemplar reviewed for tags only; the older PROJ-LEVEL template never shuffles its relation options (left as
  committed); new families are not yet placed in the notes fixture; deferred families are listed in COVERAGE.md 4a;
  Claude usage could not be measured in-session.

### Stage 1 fixes and Stage 2 families (2026-10-10, same branch)

- **Stage 1** (commit `2f96663`, details and before/after examples in `experiments/qb/STAGE1_FIXES.md`): the reviewed
  problems are fixed as new template versions (PROJ-LEVEL v3, VA-DIR v2 and v2 of the other six families). Older
  versions stay byte-identical on disk, are listed as `retired` in `instances/index.json`, and saved attempts on them
  still reopen. This supersedes the limitation above about unshuffled relation options.
- **Stage 2** (`experiments/qb/STAGE2.md`): XY-CONST v1 (20 instances) and PROJ-CONSTRAINED v1 (16). Syllabus alignment
  is labelled provisional. The independent reference also checks stored answer values now. The review sheet for the
  two families alone is `notes/data/qb/review/review-sheet-stage2.html`. The notes cards now have a collapsed
  "More practice (optional)" list: harder items are recommended after a guided question but never locked. Served:
  10 families.
- **New opt-in generator settings** (older templates are unaffected): `seed_per_variant: "variant_context"`, and the
  pool rules `fault_line_spread` and `setting_mix`.
- **Muse total:** 7 calls, 34,211 input / 80,495 output tokens, about USD 0.020 at the recorded price.
- Run the browser checks with `LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu`, because
  Chromium needs these user-space libraries on this VPS.

## The explainer commits (oldest first, on top of `ee965bf`)

| Commit | What it does |
|---|---|
| `ba65cd7` | **unit_chain rejects wrong conversion factors.** `math-quantity.js` `chainProblems` checks each factor's top = bottom (same kind and amount), and that start and result are the same quantity; unknown units named, °C refused, inch added. `notes_core.see_problems` runs it through `experiments/notes_gen/seetools.js` (Node bridge, like `figtools.js`). Notes, gallery and Solve-it pages load the engine; a failing or uncheckable chain shows a fault, never a drawing. |
| `8234552` | **New-numbers ("twin") questions never show old numbers.** `solve-build.js` maps every number in a record's words by role (unit-aware, structure such as `v^2`, `2as`, "2 forces" left alone); unaccountable text is left out; `{{answer}}` / `{{u}}` references; multipliers ("3m") follow stand-ins. `solve-view.js`: the twin's own worked answer, its Reflect pattern, "Another one" never repeats. |
| `1db61a4` | **`fill_see.py --apply` review workflow.** Stable proposal ids, `--decide` (accept/reject/remove, `--facts-checked`), dry run by default, `--write` with backups under `see_runs/backups/` (git-ignored), nothing removed unless decided, idempotent. Older run files are "legacy". Documented in `experiments/notes_gen/EXPLAINER_TOOLS.md` ("Review and apply"). |
| `f6ed9bb` | **One chemistry engine.** `frontend/notes/chem-core.js` (formulas, hydrates, ions, balancing, molar mass with overrides, empirical, ideal Aufbau vs real ground state) used by `explainers-chem.js`, `figures-chem.js` and the Python checks; `chem_formula.py` only generates `explainers-chem-data.js`. Fixed the figures' hydrate balance bug. |
| `d319efc` | **One tool catalogue.** `frontend/notes/explainer-catalog.js` (strict JSON after `=`): type, subject, group, chip, use_when, shape, prompt. Read by `explainers.js`, `notes_core`, `fill_see`, `explainer_gallery.py`. Tool names and saved note format unchanged. |
| `bbd08c3` | **Maintenance:** `backend/services/video_auto_ingest.py` cosine similarity via `_cos()`; NumPy 2.5 refused `float()` of a 1-element array (3 test failures; production runs NumPy 2.5.3 too). |
| `e2b5072` | **Maintenance:** `scikit-learn>=1.4.2` added to `backend/requirements.txt` (used by `paper_editor.py`). Production's venv does not have it yet. |
| `b64fe9e` | **Content (Phys 11 Ch 4):** owner-reviewed fixes to the three explainers Jev marked "contradicted" (4.5 Example 4.4 title; 4.8 "θ is measured from the vertical"; 4.8 centre-of-mass statement). Decisions with textbook section/page in `see_runs/70e43fcc-…review-2026-10-09.json`; old proposals and flags kept as history. |

## Guided "Solve with me" prototype (one question)

One numerical MCQ, Class 11 Physics Ch 4 Laws of Motion, §4.9, question `d8c6cfe4-1b2a-4ac8-aee3-912ac3db9f64`
(block pulled at 37° on a rough floor; answer $a = 2.24$ m/s², option A). Status: **working prototype, owner
reviewing; one question only, local preview only, not in the real notes and not deployed.**

| File | Role |
|---|---|
| `frontend/notes/solve-guided.js` / `.css` / `.html` | The activity (`QXGuided`). Four steps: match the givens (tap-to-place cards and slots, including $a = ?$), normal reaction, friction plus horizontal resultant, acceleration. One task at a time, optional help, units beside inputs, a review at the end. Numbers come from `QXMath` (exact rationals) via the plan's `chain`; nothing is hard-coded. Standalone page: `solve-guided.html?q=<id>`. |
| `frontend/notes/data/solve/guided/d8c6cfe4-….json` | The **teaching plan** (version 3): a read-only copy of the question (only the fields the page uses), givens, calculation chain, steps, hints, known slips (`mistakes`), precision rules, review, and the figure spec. Written in session, not by a pipeline. |
| `frontend/notes/solve-notes.js` / `.css`, `frontend/notes/notes-guided.html` | Notes integration. A note block `{type: "guided_practice", plan, origin}` becomes a card labelled **Additional practice** (with its origin, never presented as a textbook example) with "Solve with me" / "Continue solving" / "Review my solution" and an inline "Worked solution". The activity opens in one `<dialog>`: a side panel at ≥ 1000 px wide, full screen below (phones and portrait tablets). Back, Escape and "Back to notes" close it; the note keeps its scroll position and focus; progress is kept in `localStorage` (`qxnotes.v0.guided.<id>`) and resumes. `notes-guided.html` is `index.html` plus these files. |
| `frontend/notes/data/chapters/guided-70e43fcc/` | Preview fixture: the real §4.9 note plus one block, `gp-d8c6cfe4`, after Example 4.9. The real notes (`70e43fcc-…/4.9.note.json`) are unchanged. |
| `frontend/notes/figures-phys.js` | `free_body`, two **opt-in** additions: a force's `angle_mark` (dashed reference line, arc and label for the angle to the surface) and top-level `avoid_arrows` (labels are placed clear of arrows too). Without them every existing figure renders byte-for-byte as before (559 checked). |
| `frontend/notes/notes.js` | "Clear my practice data" also clears guided progress (key prefix `guided.`); its confirmation text says so on every notes page. |

Behaviour worth knowing:

- **Diagram.** The plan holds a structured `free_body` spec (tool + params from the figure catalogue; no
  arbitrary SVG). Values are `$id` references to the lesson's calculation, shown only once known
  (`known_after`); unknowns read "N = ?", the final answer is never drawn. Per-step `stages` fade or highlight
  parts; components are dashed and never summed. The pull is drawn at the stated 37° and calculated with the
  supplied sin 37° = 0.6, cos 37° = 0.8. `QXGuided.figureCheck` compares them: within half a unit of the stated
  ratios' last digit is a listed *approximation* (figure shown); more is an *inconsistency*, or a missing
  reference, unsupported tool, early reveal or force-count/net mismatch, and the figure is left out (the
  step works from text). Phones (≤ 600 px) start with the diagram collapsed behind "Show diagram"; the
  student's choice is kept between steps and on reopen.
- **Precision.** The acceleration step asks for two decimal places, as in the options. 2.2 → "Not precise
  enough"; 2.236 → accepted as rounding to 2.24, with a tentative note that it may come from a calculator's
  sin/cos. Intermediate values from calculator ratios (63.89, 25.56, 22.36) are "not the value this exercise
  expects" and explained as the supplied-ratio convention, not a wrong method. Exact intermediates (64, 25.6,
  22.4) must be entered unrounded. Feedback says a value "matches" a slip; it never claims to know what the
  student did.

Remaining limitations:

1. **One hand-written plan.** No generator, schema validator or second question yet; `figureCheck` and the
   precision rules are tested on this plan only. `figureCheck` knows only `free_body` and stated-ratio angles.
2. `notes-guided.html` is a copy of `index.html` with five extra includes; it will drift. The real
   `index.html` does not load `solve-notes.js`, so a `guided_practice` block there shows only its fallback
   text. Integrating means loading the three scripts there and adding the block to the real note (owner's call).
3. Progress lives in the browser only (`localStorage`); no account sync, no teacher view.
4. The fixture has no `*.verify.json`, so the preview logs one expected 404.
5. When the pull is faded (normal-reaction step), its angle-mark arc is quite light; the owner may want it
   stronger.
6. The panel breakpoint (1000 px) and phone breakpoint (600 px) were checked at 1280, 1180, 820 and 390 px
   in headless Chromium only; not yet on physical devices or other browsers.
7. "Clear my practice data" text now mentions guided progress on all notes pages, including ones without it.

## Next planned task (not started)

Generate **numerical MCQs together with reusable teaching plans**: for each new question, a plan in the same
shape as `data/solve/guided/d8c6cfe4-….json` (givens, `chain` through `QXMath`, steps, hints, known slips with
tentative wording, precision rule, figure spec chosen from the catalogue), checked automatically
(`QXGuided.compute` reproduces the answer, `figureCheck` has no problems, the options include the answer) before
any human review. Start with a few questions in the same chapter; keep the one-question prototype as the
reference. Nothing is generated or written to the database yet; model runs and DB writes need the owner's
agreement.

## Setup on this VPS (user `san`, no sudo)

- **Python:** `.venv` in the checkout (`pip install -r requirements.txt`, plus dev-only `pytest playwright==1.47.0`).
  A fresh venv from `requirements.txt` was verified (pip check clean).
- **Node 22:** installed in user space at `~/.local/opt/node-v22.20.0-linux-x64`, linked as `~/.local/bin/node`.
  `~/.local/bin` must be on `PATH` (it is in this user's shell profile). Python calls `node` for `figtools.js`
  and `seetools.js`; without it the explainer checks fail loudly.
- **Browser checks:** Playwright's Chromium is in `~/.cache/ms-playwright/`; its missing system libraries were
  unpacked (no sudo) into `~/.local/opt/chrome-deps/root`. Run browser checks with
  `LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu`.
- **Secrets:** the root `.env` holds the API and Supabase keys (git-ignored; never print or commit it). The
  backend itself loads only `backend/.env`, which does not exist here, so tests run without credentials.

## Tests (latest results, 2026-10-09, at the guided-prototype commits)

```bash
cd /home/san/projects/questions_extraction
node --test experiments/notes_gen/tests/*.test.js            # 37 pass (16 are guided_solve.test.js)
.venv/bin/python -m pytest experiments/notes_gen/tests -q     # 103 pass
node experiments/notes_gen/formula_check.js                   # pass
node experiments/notes_gen/solve_check.js                     # all samples pass
node experiments/notes_gen/chem/check_atoms.js                # 1948 pass
node experiments/notes_gen/check_ch1.js                       # 444 pass
node experiments/notes_gen/check_orbital_lab.js               # 51 pass
for f in frontend/notes/data/figures/*-*.json; do node experiments/notes_gen/figtools.js checkbank "$f"; done   # 322 figures, 0 errors
LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu \
  .venv/bin/python experiments/notes_gen/tests/browser_check.py http://127.0.0.1:8014   # 51/51 (needs the preview)
# guided prototype (needs the preview and the same LD_LIBRARY_PATH; read-only, no API or DB calls):
.venv/bin/python experiments/notes_gen/tests/guided_browser_check.py http://127.0.0.1:8014   # 98/98, standalone page
.venv/bin/python experiments/notes_gen/tests/guided_notes_check.py http://127.0.0.1:8014     # 96/96, notes at 1280/820/390 px
# (either takes --shots <dir> to save screenshots)
```

Figure compatibility for the `free_body` change was checked by rendering every bank and note figure with the
old and new `figures-phys.js` and comparing the SVG (559/559 identical); that one-off script was not committed.
To repeat it, render with `figtools.js` at the parent commit and at HEAD and diff the output.

Backend, offline (196 pass). Point every service at a closed port so nothing can reach Supabase or a model, and
leave out the three tests that use the live database:

```bash
export SUPABASE_URL=http://127.0.0.1:9 SUPABASE_ANON_KEY=offline SUPABASE_SERVICE_ROLE_KEY=offline \
  OPENAI_API_KEY=offline META_API_KEY=offline GEMINI_API_KEY=offline DEEPSEEK_API_KEY=offline JEV_API_KEY=offline \
  META_BASE_URL=http://127.0.0.1:9 OPENAI_BASE_URL=http://127.0.0.1:9 DEEPSEEK_BASE_URL=http://127.0.0.1:9 \
  GEMINI_OPENAI_BASE_URL=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 HTTPS_PROXY=http://127.0.0.1:9 \
  NO_PROXY=testserver DB_PATH=/tmp/qx-test-questions.db
.venv/bin/python -m pytest backend/tests -q -p no:cacheprovider \
  --deselect backend/tests/test_create_new_topic_subtopic.py \
  --deselect backend/tests/test_video_segment_embedding.py \
  --deselect "backend/tests/test_api_video_ingest.py::TestVideoIngestAPI::test_batch_generate_questions_endpoint_not_found"
```

The excluded three write to or read the live database. Do not run scripts that write (e.g.
`figure_bank.py`, `bank_check.py`, `fill_see.py` without `--apply`, which calls models) without the owner's
agreement.

## Preview (static, read-only, the checkout's `frontend/`)

A transient user service, bound to 127.0.0.1 only (not public). It ends if the user's systemd session ends or
the VPS reboots.

```bash
systemctl --user status qx-notes-preview      # check
systemctl --user restart qx-notes-preview     # restart
systemctl --user stop qx-notes-preview        # stop
# start again (after a reboot or stop):
systemd-run --user --unit=qx-notes-preview python3 -m http.server 8014 --bind 127.0.0.1 \
  --directory /home/san/projects/questions_extraction/frontend
```

From your own computer: `ssh -N -L 8014:127.0.0.1:8014 san@161.97.134.224`, then open

- Solve-it lab: http://localhost:8014/notes/solve-lab.html#n2
- Laws of Motion §4.5: http://localhost:8014/notes/index.html?chapter=70e43fcc-4ea1-4294-8d81-b6a797b5ca8a&topic=4.5
- Laws of Motion §4.8: http://localhost:8014/notes/index.html?chapter=70e43fcc-4ea1-4294-8d81-b6a797b5ca8a&topic=4.8
- Laws of Motion §4.10: http://localhost:8014/notes/index.html?chapter=70e43fcc-4ea1-4294-8d81-b6a797b5ca8a&topic=4.10
- Explainer gallery: http://localhost:8014/notes/explainers.html
- **Solve with me in the notes** (section 7 "Kinetic friction: a connected system", after Example 4.9):
  http://localhost:8014/notes/notes-guided.html?chapter=guided-70e43fcc&topic=4.9&src=files
- **Guided activity, standalone:** http://localhost:8014/notes/solve-guided.html?q=d8c6cfe4-1b2a-4ac8-aee3-912ac3db9f64

For phone or tablet layouts use the browser's device toolbar (≤ 600 px phone, < 1000 px full-screen panel).

(Explainers under trap/example blocks appear after "open all … details".) Do not serve it under the production
domain: the pages' absolute `/api/...` calls would reach the production backend.

## Remaining work (explainers and earlier items; guided limitations are above)

1. **22 unreviewed (legacy) explainers in Phys 11 Ch 4** (`70e43fcc-4ea1-4294-8d81-b6a797b5ca8a`), plus all the
   legacy explainers in Chem 11 Ch 2 (`3a660f57-…`, 19, of which §2.3 and the hand-placed ones never had a fact
   check) and Bio 11 Ch 2 (`1d2be7d4-…`, 24). They stay in the notes but are not accepted. List them with
   `.venv/bin/python experiments/notes_gen/fill_see.py <chapter_id> --apply` (dry run); follow
   "Migrating the older run files" in `EXPLAINER_TOOLS.md`. Owner decides; record with `--decide`.
2. **Minor display issues (pre-existing, not changed):**
   - §4.5 "Why reversal doubles the impulse": the bar's part labels are cut off ("Cancel incoming mo…"); the
     full labels are in the legend.
   - §4.8 figure: two style warnings, force vectors labelled "F3" without maths formatting.
   - `cmp-*` comparison folders in `frontend/notes/data/chapters/` hold four old molecule figures that do not draw.
3. **Before any deploy (owner's call):** install scikit-learn in production's venv; production also lacks the
   NumPy fix (`bbd08c3`).
4. Twin texts are cautious by design: ratio wording ("double the speed") and same-value-without-unit texts are
   hidden, not rewritten (e.g. n3's shortcut). Records can use `{{answer}}` / `{{<given>}}` instead.

## 2026-10-10 — Whole-chapter question practice (Codex)

Motion in a Plane now has 19 served families, 60 variants and 340 representative questions, with all 10 retired versions / 122 questions preserved. All content remains in_review. Every original template/pool is protected by a Git-content-hash regression check. The whole-chapter notes preview has at most two practice cards per section; production notes and the database are unchanged.

Read `experiments/qb/CHAPTER_COMPLETION_2026-10-10.md` for changes, tests, review commands and release gates, and `experiments/qb/BENCHMARK_COMPLETION_2026-10-10.md` for the bounded official/public comparison. Official syllabus documents and the Exemplar were consulted directly, without importing source questions or diagrams into blueprints. Aakash difficulty equivalence remains unverified. The chapter's core practice implementation is ready for Claude/subject review, not certified exam readiness or automatic publication.

Key fixes for review: unit-checked vector magnitude/direction/square-root operations; correctly labelled calculated MCQs/matching; strict maths-rendering audit; specific completed-attempt reopening; optional explanations explicitly self-reviewed; three-line XY error analysis; actual recommendation-label transition coverage. See the commit diff and completion tests. No model API calls, database writes, migrations, merge or deployment in this batch.


### Claude review fixes (2026-10-10)

Read `experiments/qb/REVIEW_FIXES_2026-10-10.md` before approving the chapter. Review base is `11490e9080a92a6fc8fe53930dfb703f13652788`; compare the full follow-up diff. Five new versions fix revealing prompts, numeric-option guessing patterns, signed working, assertion/reason variety and XY three-line error coverage. The independent reference now exercises statement identities/counterexamples and reconstructs XY incorrect lines. Statement meaning and assertion/reason explanatory links still require subject judgement.

Current served set: 19 families / 350 instances. Retired: 15 versions / 250 instances; total 600, with 129 authored reference cases. Earlier template/pool files and the historical 36-question Stage 2 sheet are preserved. All content stays `in_review`; no production/database/deployment changes or model calls.

The review identified three remaining core formats: deriving velocity/acceleration from r(t), directly finding y(x), and graphical triangle/parallelogram addition. Do not describe complete assessment coverage or institute equivalence. Neutral IDs remove the obvious option-ID clue only: browser JSON still contains practice answers and is unsuitable for secure exams. Additional chapter configuration is still needed to reuse the engine.

## 2026-10-11 — Units and Measurement Exemplar pipeline setup

New standalone third-pipeline setup: `backend/services/exemplar_interactive.py`.
Existing Exemplar v1/v2/importers/banks are untouched. Metadata-only inspection
found chapter `22a92853-a286-4b55-bbe4-5af14603ecc7` has neither Exemplar PDF link.
`inspect` reports readiness; `smoke` runs original fixtures offline; `author` is
wired to Muse contributor but requires an explicit paid flag and a reviewed
transcribed source bundle. No paid calls, PDF extraction, DB/migration writes,
publication or question deletion occurred. Actual PDF extraction is next phase,
after owner/Claude checks this setup and PDFs are supplied.

Preview: `/notes/exemplar-interactive.html`, original samples only. Uses existing
Guided Solve renderer with an optional chapter title and a new page-only unit
adapter. Old answer/rendering files and bank snapshots remain unchanged.

Contracts/commands/functionality-only Claude handover:
`experiments/qb/exemplar_interactive/README.md` and `CLAUDE_HANDOVER.md`.
14 setup Python checks, 6 unit-adapter Node checks, 3 new browser checks and
existing 8 guided Python checks pass. Existing guided structural/trace check:
22 questions, 189 arithmetic traces, 15 decision steps, zero errors.
Physics verification of future Muse solutions is explicitly pending; setup does
not pretend structural checks verify physics or permissions.
