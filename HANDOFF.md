# Handover: explanation and learning tools (2026-10-09)

Checkout: `/home/san/projects/questions_extraction` on the VPS, branch `main`. These 8 commits are **local only:
not pushed, not deployed**. Production (`/home/san/apps/questions_extraction`, systemd `questions_extraction.service`,
port 8001, behind Caddy at load.sadhanapath.online) is on **`ee965bf`** and was not changed.
**Do not push or deploy unless the owner asks.**

## The commits (oldest first, on top of `ee965bf`)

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

## Tests (latest results, 2026-10-09, at `b64fe9e`)

```bash
cd /home/san/projects/questions_extraction
node --test experiments/notes_gen/tests/*.test.js            # 21 pass
.venv/bin/python -m pytest experiments/notes_gen/tests -q     # 103 pass
node experiments/notes_gen/formula_check.js                   # pass
node experiments/notes_gen/solve_check.js                     # all samples pass
node experiments/notes_gen/chem/check_atoms.js                # 1948 pass
node experiments/notes_gen/check_ch1.js                       # 444 pass
node experiments/notes_gen/check_orbital_lab.js               # 51 pass
for f in frontend/notes/data/figures/*-*.json; do node experiments/notes_gen/figtools.js checkbank "$f"; done   # 322 figures, 0 errors
LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu \
  .venv/bin/python experiments/notes_gen/tests/browser_check.py http://127.0.0.1:8014   # 51/51 (needs the preview)
```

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

(Explainers under trap/example blocks appear after "open all … details".) Do not serve it under the production
domain: the pages' absolute `/api/...` calls would reach the production backend.

## Remaining work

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
