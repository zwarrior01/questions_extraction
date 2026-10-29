# How to fill the question sheet

For the owner. You fill a Google Sheet with two tabs; a coding agent (Claude Code or Codex) checks it, writes a
solution for every question and loads everything into Supabase. The agent's side is in `AGENT_GUIDE.md`.

Two templates to start from (copy the header row exactly):
- `intake/template_patterns.csv`: the patterns tab (Biological Classification, Kingdom Fungi)
- `intake/template_questions.csv`: the questions tab, one example of every question type, same chapter

## Step by step

1. **Make a Google Sheet with two tabs**, `patterns` and `questions`. Paste the header row of each template into row 1.
2. **Fill the `patterns` tab for the chapter first**: every model, then its levels, then their variants (one row each).
3. **Fill the `questions` tab**: one question per row. Give each question its main variant in `pattern`.
4. **Download each tab as CSV**: File › Download › Comma-separated values (.csv). You get two files.
5. **Give both files to the agent** (attach them, or share the Drive link) and say:
   *"Load these with experiments/solution_player/AGENT_GUIDE.md, batch `<name>`, prefix `<ABCD>`."*
   - batch: a name for this set, e.g. `bio11_classification_1` (a trial: start it with `test_`)
   - prefix: 4 capitals for the solution ids, e.g. `BCLA`
6. **The agent:** loads the patterns, checks every question, finds the subtopic ids, writes and checks each solution,
   then loads the questions with their patterns and solutions. It does not invent questions and does not change
   your key: if it thinks a key is wrong, it tells you and leaves that row out.
7. **You get back** a list of what was loaded and anything left out (and why). Fix those rows in your sheet and send
   only them again.
8. **Next chapter:** a new `patterns` tab for it, then its questions. To add questions to a chapter whose patterns are
   already loaded, send only the `questions` tab.

## Tab 1: `patterns` (one row per model, level and variant)

| column | fill it? | what to write | example |
|---|---|---|---|
| `class` | yes | the class number | `11` |
| `subject` | yes | the subject | `Biology` |
| `chapter` | yes | the chapter name (without its number) | `Biological Classification` |
| `chapter_id` | **leave blank** | the agent fills it | |
| `code` | yes | your label; you may rename it later | `A`, `A1`, `A1.2` |
| `kind` | yes | `model`, `level` or `variant` | `variant` |
| `parent` | yes (not for a model) | the code it sits under: a level's model, a variant's level | `A1` |
| `name` | yes | a short name | `Two zeros by the formula` |
| `description` | optional | what this kind of question is | |
| `common_mistakes` | optional | mistakes students make here, one per line in the cell | `sign error in b²−4ac` |
| `status` | leave blank | blank = in use; `retired` = no longer used (see below) | |
| `replaced_by` | leave blank | only with `retired`: the code of the new pattern | |
| `pattern_id` | **leave blank** | the agent fills it after the first load; **keep it** from then on | |

Rules
- Order: a model, then its levels, then their variants (a parent before its children).
- A variant sits under a level, a level under a model. Questions are linked to **variants** only.
- A code is used once per chapter. Codes repeat across chapters (every chapter can have an `A1.2`).
- **Renaming** a code or a name: just change it (keep `pattern_id`).
- **Changing what a pattern means** (or moving it to another level): do not edit it. Set its `status` to `retired`,
  write the new code in `replaced_by`, and add the new pattern as a new row. Old student answers keep their old
  meaning this way. Never delete a row that has a `pattern_id`.

## Tab 2: `questions` (one row per question)

| column | fill it? | what to write | example |
|---|---|---|---|
| `id` | **yes** | your own id, unique, never reused (stops a question from being loaded twice) | `BC_0001` |
| `question_type` | **yes** | one of the six types below | `statements` |
| `subject`, `class`, `chapter` | **yes** | as in the patterns tab | `Biology`, `11`, `Biological Classification` |
| `subtopic` | **yes** | the subtopic name, as close as you know it | `Ascomycetes` |
| `subtopic_id` | leave blank | the agent finds it | |
| `question` | **yes** | the question; maths inside `$...$`; statements, A and R each on their own line in the cell (Ctrl+Enter / Cmd+Enter) | |
| `option_1` … `option_4` | yes, except `true_false` and `open` | the options, without "(1)" or "(a)" | `Penicillium` |
| `column_a`, `column_b` | `match` only | one item per line: `A. Pileus` … / `I. Ring on the stalk` … | |
| `answer` | **yes** | the key, as below | `2` |
| `explanation` | **yes** | why that is the answer; the solution page is written from it, so the reasoning matters more than polish | |
| `pattern` | **yes** | the main variant it tests (its code in the patterns tab) | `A2.1` |
| `other_patterns` | optional | other variants it also tests | `A2.2, B1.3` |
| `difficulty` | recommended | 1 (easy) to 5 (hard); separate from the pattern | `3` |
| `image_url` | optional | a public link to the question's picture | |
| `figure` | optional | a diagram to draw, in plain words (the agent picks the figure tool) | `mushroom, parts 1–4 numbered` |
| `exam`, `year` | past papers only | | `NEET`, `2023` |
| `notes` | optional | anything for the agent (a doubt about the key, the source) | |

### The six question types

| `question_type` | use it for | how to write the question | `answer` | in the template |
|---|---|---|---|---|
| `mcq` | one correct option of four | the question; the options in `option_1`…`option_4` | the option number: `2` (also accepted: `B`, `(2)` or the option's text) | BC_0001, BC_0007 |
| `statements` | "Which statements are correct?" | the line asking, then each statement on its own line: `A. …`, `B. …` (or I, II, …); the options are the combinations (`A, B and D only`) | the option number | BC_0002 |
| `assertion_reason` | Assertion (A) and Reason (R) | `Assertion (A): …` on one line, `Reason (R): …` on the next; the four standard options in `option_1`…`option_4` | the option number | BC_0003 |
| `match` | List I with List II | the instruction in `question`; the items in `column_a` and `column_b`; the options are the matchings (`A-II, B-III, C-I, D-IV`) | the option number | BC_0004 |
| `true_false` | a statement to judge | the statement; no options | `True` or `False` | BC_0005 |
| `open` | a written answer (no options) | the question; no options | the expected answer, in a sentence or two | BC_0006 |

Questions with a diagram: any type can have one. Give a link in `image_url`, or describe it in `figure` (BC_0007).
A figure never names the part being asked: the agent numbers the parts instead.

## What you never fill

`subtopic_id`, `chapter_id`, `pattern_id` (until the agent gives it back), and anything about the solution: the agent
writes the solution, its steps, tables and figures from your `explanation`.
