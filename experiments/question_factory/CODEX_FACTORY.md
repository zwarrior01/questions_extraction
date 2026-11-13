# The question factory, run by Codex (no API)

You make one chapter's practice MCQs, end to end: the chapter's pattern map, the questions with their figures
and worked solutions, every check, and an export the owner reviews in ChatGPT and then loads into Supabase. You
are the writer; the program (`./qf.sh`, run from `experiments/question_factory/`) gives you each step's
instructions and checks everything you write. **Never work around a check: fix what you wrote.**

What students get from this is the whole point: questions that are correct, unambiguous, exam-standard (CBSE,
JEE Main, NEET) and original, with figures that show the situation and solutions that teach. A wrong key or a
figure that gives the answer away is worse than no question.

## The steps

| step | command | you |
|---|---|---|
| 0 | `./qf.sh chapters <words>` | find the chapter's slug |
| 1 | `./qf.sh start <slug>` | |
| 2 | (references) | collect real exam questions of the chapter (below) into `chapters/<slug>/refs/` |
| 3 | `./qf.sh prompt map <slug>` | read `prompts/map.md`, write `pattern_tree.json`, then `./qf.sh check map <slug>` until 0 problems |
| 4 | `./qf.sh prompt level <slug> <L>` | for every level: read `prompts/level_<L>.md`, write `drafts/<L>.json`, then `./qf.sh check level <slug> <L>` until it passes |
| 5 | `./qf.sh figures <slug>` | every question waiting for a drawing gets one: reuse a tool, or make one with figkit |
| 6 | `./qf.sh finalize <slug>` | |
| 7 | `./qf.sh blind pack <slug>` | STOP: commit, push, and say the blind solve needs a new session (CODEX_TASK_BLIND.md) |
| 8 | (blind session) `./qf.sh blind check <slug>` | disagreements go back to step 4 for those questions |
| 9 | `./qf.sh render <slug>`, `./qf.sh export <slug>` | commit and push `chapters/<slug>/` (export/ is what the owner reviews) |

`./qf.sh status <slug>` says where a chapter is and what comes next. Commit after each step that passes.

## Step 2: references (what the chapter is examined with)
The pattern map must cover every kind of question the chapter is examined with, so look at real ones:
- the URLs in `SOURCES.md` and in the environment variable `QF_SOURCES` (comma separated), when set;
- NCERT exercises and Exemplar for the chapter, JEE Main and Advanced papers (official archives first), NEET
  papers, and reputable chapter-wise previous-year question pages;
- the chapter's chunks already list what the book teaches; references show how it is asked.

Save each source's text as `chapters/<slug>/refs/<label>.txt` and list it in `chapters/<slug>/refs/sources.json`:
`[{"file": "jee_main.txt", "label": "jee", "what": "JEE Main previous-year questions, Mechanical Properties of Solids", "url": "..."}]`.
`refs/` is never committed (the texts are copyrighted): use them to see WHICH kinds of question exist and how hard,
never to copy wording or numbers. If you cannot reach the web, say so in your final note and continue with the
syllabus and SOURCES.md.

## Step 4: writing (the prompt says it all; the points people get wrong)
- One item per variant, at the variant's difficulty, in exactly its form. Original situation and numbers.
- **Never do arithmetic for the key.** A question whose options are numbers carries a `plan` (the wordless solver's
  format, in the prompt); the program solves it and checks that exactly your keyed option is right and no other
  is within 2 %.
- Numbers in Unicode (`2.0 × 10¹¹ N m⁻²`), no LaTeX in a numerical stem. Numerical options at most 3 significant
  figures, as the book writes them (`8.49 × 10⁴ Pa`, not `84882.6 Pa`), with the plan's option values rounded the same.
- State every assumption the answer needs (e.g. "the same Bernoulli constant above and below the wing").
- Every item has its `solution` (title, ask, plan, 2-5 steps of 1-4 lines, mistake, remember) and a reason for
  every wrong option (`distractors`). Never name an option by its letter or number anywhere.
- Figures: a tool's name and params (`./qf.sh tool list`, then `./qf.sh tool <name>` for its params). The figure
  shows the situation with the given values or symbols, never the answer, never the outcome asked about. When no
  tool can draw it faithfully: `"figure": {"needs_tool": "<what to draw>"}` and a stem complete in words.
- When the options ARE objects (four columns, three wires), a figure draws each one, named by option number
  `(1)`-`(4)`. Such options (and Assertion-Reason's four standard ones) are never shuffled, so put the correct
  option where you choose, not always first.

## Step 5: figures that no tool draws yet
For each question `./qf.sh figures <slug>` lists:
1. A tool that draws it faithfully exists (`./qf.sh tool list`): put `{"fig", "params"}` in that item's `figure`
   in its drafts file and check the level again.
2. None does: make one with figkit (`experiments/figkit/FIGKIT.md`, the whole loop: brief, `new`, draw, `check`,
   look at the sheet, REVIEW.md answers). The brief's `situations` names the questions it serves, as
   `"<Chapter name> <variant>: what is drawn"`. One general tool for every request it can serve. Then attach it as
   in 1. Your tool stays in `figures-lab.js`: the reviewer promotes it after reading your review; until then the
   loader holds back the questions that use it, so make it well.

## More questions: sets
A chapter's first questions are set 1 (one per variant). Set k adds one more question per variant on the same map:
`./qf.sh prompt level <slug> <L> --set k` lists the earlier questions of each variant; you write
`drafts/<L>-s<k>.json` and `./qf.sh check level <slug> <L> --set k` checks it like any level and refuses a question too
close to an earlier one (a reworded copy, or the same numbers). Never edit an earlier set's drafts unless a fix names them.

## Step 8: blind solve (a different session)
The blind session solves `blind/BLIND.md` without seeing the keys, and `blind check` compares. A disagreement means
the question is ambiguous, wrong, or the solver slipped: open the question in a writing session and fix the
question (or its key), never the answer file. Then check the level, finalize and pack again: only the changed
questions are packed.

## Step 9 and after
`export/` holds `questions.csv` (one row per question, with the reviewer's empty columns), `figs/`, `patterns.csv`,
`solutions/`, `fingerprints.json` and `REVIEW_PACK.md` (the owner pastes it into ChatGPT). The owner commits the
review as `export/questions.verified.csv`. Rows marked `fix` come back to you with CODEX_TASK_FIX.md. Loading into
Supabase (`./qf.sh load`) is the owner's step.

## Rules
- Work only in `experiments/question_factory/chapters/<slug>/`, `frontend/notes/figures-lab.js` (your new tools'
  blocks) and `experiments/figkit/briefs|reviews/`. Do not change the factory, figkit, the solver or the book packs.
- Do not copy reference questions. Do not invent physics beyond the textbook passages.
- If a check seems wrong, do not get around it: write it in your final note under "factory issues".
- Finish each session with a short note in `chapters/<slug>/NOTES.md`: what you did, what is left, anything you
  are unsure of, factory issues.
