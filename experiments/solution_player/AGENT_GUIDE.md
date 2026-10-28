# Agent guide: from the owner's question CSV to the app

For Claude Code or Codex. The owner gives you a CSV of questions (in the chat, or as a Google Drive link). You do
not invent questions: you take those rows, finish what is missing, write each question's solution from the owner's
explanation, check it, and load the question and its solution into Supabase. No model API keys are needed: you are
the author. Run everything from the repo root.

```
owner's CSV ──import──▶ intake/<batch>.csv ──check──▶ finish rows ──stub──▶ questions/<id>.json
                                                                              │ write the solution (from 'explanation')
                                                          load ◀── check ◀────┘ (the build must PASS)
                                                           │
                                                           ▼
                                questions row (batch) + its solution, published and linked
```

Setup: `.venv/bin/python` (has supabase, sympy, Pillow), `node` (checks figures and equations), and `.env` with
`SUPABASE_URL` and `SUPABASE_SERVICE_ROLE_KEY`. Below, `PY=.venv/bin/python`,
`T=experiments/solution_player/tools/intake.py` and `I=experiments/solution_player/intake`.

## 1. The owner's CSV

The format, with a worked example of every question type: **`intake/sample_questions.csv`**. One question per row;
only `question` and `answer` are required, anything else may be blank.

| column | what goes in it |
|---|---|
| `id` | the owner's own id for the row (optional; keeps re-imports from duplicating) |
| `question_type` | `mcq` (default), `statements`, `assertion_reason`, `match`, `true_false`, `open` |
| `subject`, `class`, `chapter`, `subtopic` | names, as the owner knows them |
| `subtopic_id` | the uuid in the `subtopics` table, if the owner knows it (usually you find it) |
| `question` | the stem, LaTeX inside `$...$`; each statement / A / R on its own line (a new line inside the cell) |
| `option_1`..`option_4` | the options, without "(1)" |
| `column_a`, `column_b` | match questions: one item per line, `A. Typhoid` / `I. Fungus` |
| `answer` | `2`, `B`, `(2)` or the option's text; `True`/`False`; for `open`, the expected answer |
| `explanation` | the owner's explanation: **the solution is written from it** |
| `image_url` | the question's diagram, if it has one (public URL) |
| `figure` | or a diagram drawn live by the notes' figure library: `{"fig": "anatomy", "params": {...}}` (section 3) |

If the owner shares a Google Drive link, read the file with the Drive connector (`download_file_content`, export
`text/csv`, then `base64 -d` into a file) or ask the owner to paste or attach the CSV. Do not create files in their Drive.

## 2. Import and check

```bash
$PY $T import my_questions.csv $I/<batch>.csv --batch <batch> --prefix ABCD   # ABCD: 4 capitals for the solution ids
$PY $T check $I/<batch>.csv
```
`import` makes the work sheet (`intake/<batch>.csv`, more columns: `status`, `check`, `solution_id`, ...); `check`
gives each row a status and writes in its `check` column what is still missing:

| status | meaning |
|---|---|
| `todo` | something is missing or wrong; `check` says what |
| `ready` | the question is complete; next: its solution |
| `solved` | the solution builds and matches the row; next: load |
| `loaded` | in the database (`db_question_id`) |
| `skip` | set by you or the owner: left out on purpose |

Batch names: a real batch gets the owner's name for it; a trial run gets `test_<something>` (easy to delete, below).

## 3. Finish the rows (until every row is `ready`)

Edit the work sheet (`intake/<batch>.csv`), never the owner's file.
- **Subtopic:** `$PY $T find "pollination" --class 12` lists matching subtopics with their path; put the id in
  `subtopic_id`. If nothing fits, use the nearest and say so in `notes`.
- **Type:** statements I–IV or A–E → `statements`; "Assertion (A) … Reason (R)" → `assertion_reason`; List I /
  List II → `match`.
- **The key** is the owner's. If you believe it is wrong, do not change it: write why in `notes`, set `skip`, and
  tell the owner.
- **A diagram** given as a scan of the whole question: crop it and upload it (bucket `question-media`) with
  `$PY $T figure $I/<batch>.csv ABCD_Q003 --crop x0,y0,x1,y1` (needs `image_path`, the local scan); look at the
  crop. `--none` clears `image_url` when the scan was only text.
- **A diagram the figure library can draw** (cells, organs, fungi, apparatus, graphs, ...; see `/notes/figures.html`):
  prefer it to a picture. Put its values in `figure` as JSON, e.g.
  `{"fig": "anatomy", "params": {"base": "agaricus", "labels": ["pileus", "gills", "annulus", "stipe"], "label_mode": "numbers"}}`.
  The owner may only describe the diagram ("mushroom, parts numbered"): then you choose the tool and its values.
  Look at it: `/solution/figure.html?spec=<the JSON, url-encoded>`. `check` refuses a figure whose tool or values are wrong, and one
  that **shows the answer** (a part's name written on an identify-the-part figure: use `"label_mode": "numbers"` or
  `"blank"`). Then `$PY $T figure $I/<batch>.csv ABCD_Q011 --render` makes its PNG (a copy for screens that cannot draw
  it) into `image_url`; run it again whenever `figure` changes (`check` says so).
- `check` again.

## 4. Write each solution

`$PY $T stub $I/<batch>.csv` writes `questions/<solution_id>.json` with the question already filled in from the row
and the owner's explanation in `source.explanation`. Never edit the `question` block by hand: change the row and run
`stub --refresh`. Replace every `TODO` (the build refuses any left):

- **Use the owner's explanation.** It is the content: turn it into steps, in the same order of reasoning. Add only
  what makes it clearer (a comparison, the reason behind a fact). Do not contradict it; if it is wrong or thin, say so
  to the owner.
- `meta.title` (a short name), `ask` (what is asked, plainly), `plan` (how to think about it, one line), `steps` (2–4
  steps of a few blocks), `mistake`, `remember`, and `why_wrong` on every wrong option ("Why not the others").
  Written answers: `answer.model`, one sentence per point.
- **Tools** (formats with examples: `explain_tools/*.json`; gallery: `frontend/solution/tools.html`):
  `text` (a few short lines), `compare` (2–3 columns, point by point), `venn` (only A / only B / both),
  `flowchart` (processes, causes, tests; colour `groups` with a key; `detail` opens on a tap), `reaction`
  (a plain-text equation with its coefficients; the build refuses one that does not balance).
- **Figures** stay pinned above the steps, like the numericals': `"figure"` at the top level of the spec.
  - The question's diagram: `{"image": "<image_url>", "alt": "what it shows"}`.
  - Or a figure of the notes' library (`{"fig": "anatomy", "params": {...}}`: cells, organs, taxonomic hierarchy,
    cycles, graphs, apparatus; list them with `node -e "const F=require('./frontend/notes/figures.js');..."` or see
    `/notes/figures.html`). Words written `[[nucleus|the round body]]` light that part; a step can change the
    figure (`"figure": {"params": {"label_mode": "text"}}`).
- **By question type:** statements → one line per statement, true or false and why; assertion-reason → judge A, judge
  R, then whether R explains A; match → a `compare` table, one row per item; true/false → what is wrong, and the
  corrected statement in `answer.note`; equations → `reaction`.
- Short sentences, one idea each, in a student's words. Say why, not just what.
- Worked examples: `questions/TEST_Q001.json` … `TEST_Q010.json` (made from `sample_questions.csv`), and the blueprint
  of each layout: `CONC_Q001` (MCQ), `STMT_Q001` (statements), `ASRN_Q001` (assertion-reason), `MTCH_Q001` (match),
  `TRUF_Q001` / `HIER_Q001` (true/false), `OPEN_Q001` / `DEFN_Q001` (written), `SEQU_Q001` (flowchart),
  `LABL_Q001` / `BINO_Q001` (library figure with word links), `TEST_Q003` / `TEST_Q009` (the question's own diagram),
  `TEST_Q011` (the question's figure drawn live from `figure`, numbered; the solution names the parts).

Build until it passes: `$PY experiments/solution_player/tools/solspec.py build ABCD_Q001`. Fix the solution, never
the checker. `$PY $T check $I/<batch>.csv` then marks the row `solved`. Look at the page:
`python3 -m http.server 8027 --directory frontend` → `http://127.0.0.1:8027/solution/?q=ABCD_Q001`, and run
`$PY experiments/solution_player/tests/browser_check_tools.py http://127.0.0.1:8027 --only ABCD_Q001`.

## 5. Load

```bash
$PY $T load $I/<batch>.csv --dry-run     # what would be written
$PY $T load $I/<batch>.csv               # each 'solved' row: a questions row + its solution, published and linked
```
The questions row gets the batch, the subtopic (and its `question_subtopics` link), `media_url` = `image_url`,
`figure_spec` = `figure` (the live figure; the app shows it with `/solution/figure.html?q=<db_question_id>&embed=1`, white
background, and falls back to `media_url`), and `explanation = NULL`: a question's explanation is its published
solution in `question_solutions`. `figure_spec` needs `backend/migrations/20261028_question_figure_spec.sql` applied
once (the owner runs it in the Supabase SQL editor; `load` says so if it is missing). `figure --render` on a row that
is already loaded updates its `figure_spec` and `media_url` too. `db_question_id`
and `status = loaded` are written back after every row. Commit `intake/<batch>.csv` and `questions/*.json`, and tell
the owner what was loaded (ids, anything skipped). The app opens `/solution/?q=<db_question_id>`.

**Remove a test batch** (solutions first: their link to the question is `on delete set null`):
```sql
delete from question_solutions where question_id in (select id from questions where batch = 'test_questions');
delete from question_subtopics where question_id in (select id from questions where batch = 'test_questions');
delete from questions where batch = 'test_questions';
```

## Not covered yet

Numericals (schema 3.0, proved formulas and their own figures) are written by hand as in `README.md` ("Add another
question"); `intake.py stub` makes theory (3.2) specs only.
