# Handover: explanation and learning tools, guided "Solve with me" prototype (2026-10-09)

Checkout: `/home/san/projects/questions_extraction` on the VPS, branch `main`, pushed to `origin`
(github.com/zwarrior01/questions_extraction) on 2026-10-09. **Nothing here is deployed.** Production
(`/home/san/apps/questions_extraction`, systemd `questions_extraction.service`, port 8001, behind Caddy at
load.sadhanapath.online) is on **`ee965bf`** and was not changed. No database content was written.
**Do not deploy unless the owner asks.**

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
