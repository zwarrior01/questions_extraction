# Agent guide: from the owner's question CSV to the app

For Claude Code or Codex. The owner gives you a CSV of questions (in the chat, or as a Google Drive link). You do
not invent questions: you take those rows, finish what is missing, write each question's solution from the owner's
explanation, check it, and load the question and its solution into Supabase. No model API keys are needed: you are
the author. Run everything from the repo root.

```
owner's patterns tab ──patterns──▶ problem_patterns (models > levels > variants of a chapter)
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

The owner fills the sheet as in **`OWNER_SHEET_GUIDE.md`** (templates: `intake/template_patterns.csv`,
`intake/template_questions.csv`: one example of every question type, with patterns). More worked examples:
**`intake/sample_questions.csv`**. One question per row;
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
| `pattern` | the main variant the question tests, by its code in the patterns tab (`A1.2`) |
| `other_patterns` | other variants it also tests: `B2.1, C1.3` (linked as secondary) |
| `difficulty` | 1–5, separate from the pattern (`questions.difficulty_level`) |
| `exam`, `year` | past papers: `NEET`, `2023` |
| `notes` | anything for you; kept in the work sheet's `notes` |
| `image_url` | the question's diagram, if it has one (public URL) |
| `figure` | or a diagram drawn live by the notes' figure library: `{"fig": "anatomy", "params": {...}}` (section 3) |

If the owner shares a Google Drive link, read the file with the Drive connector (`download_file_content`, export
`text/csv`, then `base64 -d` into a file) or ask the owner to paste or attach the CSV. Do not create files in their Drive.

### The patterns tab

The owner groups each chapter's questions into **models** (A), **levels** (A1) and **variants** (A1.2), so a student
practises every kind of question once instead of many of one kind, and their mistakes show which kind is weak. The
tab, one row per model, level and variant (format: **`intake/template_patterns.csv`**):

| column | what goes in it |
|---|---|
| `class`, `subject`, `chapter` | the chapter, by name (or `chapter_id`, when the name is in several classes) |
| `code` | the owner's label: `A`, `A1`, `A1.2`. Only a label: it may be renamed later |
| `kind` | `model`, `level` or `variant` |
| `parent` | the code of its parent (a level's model, a variant's level); blank for a model |
| `name`, `description` | what the pattern is |
| `common_mistakes` | one per line (`problem_patterns.common_misconceptions`) |
| `status` | blank = `active`; `draft`; `retired` |
| `replaced_by` | for a retired pattern: the code of the one that replaces it |
| `pattern_id` | blank: filled in after the first load; keep it, it is how a renamed code stays the same pattern |

Load it before the questions that use it, and commit the sheet with the ids filled in:
```bash
cp <the owner's tab as CSV> $I/<chapter>_patterns.csv
$PY $T patterns $I/<chapter>_patterns.csv --dry-run    # what would be written; problems in the 'check' column
$PY $T patterns $I/<chapter>_patterns.csv              # writes problem_patterns, fills pattern_id and chapter_id
```
The tree is `parent_id` in the database, never read from the codes. Once a pattern is active, its kind, parent and
chapter cannot change (the database refuses it): its meaning is fixed, so answers given earlier keep their meaning. To
change the meaning, set `status` = `retired` on the old row, `replaced_by` = the new code, and add the new pattern
as a new row (it may reuse the code). Never delete a pattern row from the sheet to change it.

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
- **Pattern:** `pattern` must be a current variant of the chapter of the row's subtopic (`check` says when it is not,
  or when the chapter has no patterns loaded yet). The owner chooses it; if a row has none, ask the owner rather than
  guess.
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
  (a plain-text equation with its coefficients; the build refuses one that does not balance), `maths` (a
  calculation that moves with the scroll: `{"eq": "3x + 7 = 22", "solve": "x"}`, `{"longdiv": [1, 3]}` or a maths
  figure `{"tool": "fraction_bar", "params": {...}}`; examples in `questions/MATH_Q001`–`Q003`). Any maths working
  goes in `maths` blocks, never as typed-out arithmetic. Link a `maths` block to the written line before it in the
  same step: `"in"` (a number written in that line, else in the Asked line or the question) is copied into the
  picture, and `"out"` (the answer exactly as written inside `$...$` in that line, e.g. `"$2^5\\times3$"` for
  `"$96=2^5\\times3$"`) flies back into its blank place. Put the text block first, then the maths block; give each
  number its own step. The build refuses links it cannot find (examples: the notes' Real Numbers worked examples,
  `experiments/notes_gen/claude_notes/math10_ch1/examples.py`).
- **Every calculation uses the maths tools, in every subject and class.** Physics, chemistry, biology and maths
  alike, Class 6 to 12, theory or numerical: making a quantity the subject (terms crossing "=", a factor becoming a
  divisor), multiplying or dividing, cancelling, a fraction becoming a decimal, long division, HCF/LCM and prime
  factors go in `maths` blocks (in a numerical, a line `{"why": "...", "maths": {...}}`), linked to the written line with
  `in` and `out`. Show the formula rearranged first (`{"eq": "v = u + at", "solve": "a"}`), then the numbers
  (`{"eq": "4a = 20", "solve": "a"}`). Not covered by a tool yet: powers and powers of 10 (scientific notation),
  square roots, logarithms, adding decimals, units. Write those as plain lines and add a request to
  `experiments/notes_gen/FIGURE_REQUESTS.md` (`<question or chapter> maths: what the calculation needs`).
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
The questions row gets the batch, the subtopic (and its `question_subtopics` link), `difficulty_level` = `difficulty`,
its variants in `question_pattern_map` (`pattern` as `primary`, `other_patterns` as `secondary`, `mapping_source` =
`owner`, `review_status` = `approved`), `media_url` = `image_url`,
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
delete from question_pattern_map where question_id in (select id from questions where batch = 'test_questions');
delete from questions where batch = 'test_questions';
```

## Not covered yet

Numericals (schema 3.0, proved formulas and their own figures) are written by hand as in `README.md` ("Add another
question"); `intake.py stub` makes theory (3.2) specs only.
