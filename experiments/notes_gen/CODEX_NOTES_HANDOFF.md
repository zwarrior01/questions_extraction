# Codex handoff: write chapter notes with the live figure tools (no paid APIs)

You are writing study notes for NCERT chapters in this repo. **You write every note yourself**, as JSON, in this
session. No model API is called at any point, by you or by any script you run. This replaces the old pipeline
(`chapter_notes.py`, `notes_pipeline.py`, `generate_notes.py`), which sends prompts to paid models: **do not run those
scripts, and do not call any function that sends a request to a model** (see "Hard rules").

The figures are already built. Each chapter has a bank of interactive textbook figures (Play, sliders, taps). Your job
is the text around them: a note per textbook topic that teaches every fact of the section and links its words to the
parts of the figures.

## Hard rules

1. **No paid APIs.** Never run `chapter_notes.py`, `notes_pipeline.py`, `generate_notes.py`, `verify_notes.py`,
   `compare_models.py` or any `*_llm_*` script. Never call `notes_core.check`, `notes_core.coverage_problems`,
   `coverage_verdicts`, `realtime`, `batch`, `run_topic`, `attempt` or `chapter_notes.propose_subtopics`; they call
   models. `claude_notes/check_chapter.py` runs every check that is safe.
2. **The database is read-only.** Never insert, update or delete rows. Never call `chapter_notes.store_in_db`.
   `dump_sources.py` only reads.
3. **Never deploy** and never push to production. Work on your own branch (see "Git"). The owner merges.
4. **Don't edit the figure code**: `frontend/notes/figures*.js`, `frontend/notes/data/figures/*.json` and
   `experiments/notes_gen/banks/*`. Claude maintains them. If a figure is wrong, missing a part, or can't show what
   the text needs, add an entry to `experiments/notes_gen/FIGURE_REQUESTS.md` and carry on with the note.
5. **Copy figures exactly.** A figure block takes `fig_id`, `tool` and `params` from the topic's source file
   unchanged. Never invent a figure, a tool or a part id.
6. Don't change shared code (`notes_core.py`, `notes.js`, the spec files). If a check looks wrong, say so in your
   report instead of changing it.
7. **Every calculation uses the maths tools, in every subject.** Rearranging a formula, multiplying, dividing,
   cancelling, fraction to decimal, long division, HCF/LCM and prime factors are moving maths pictures linked to the
   written lines (`in`/`out`), never typed-out arithmetic alone: in notes through `solved_example` (see step 2 and
   "Maths chapters"), in solutions through `maths` blocks (`experiments/solution_player/AGENT_GUIDE.md`).

## The spec and the reference notes

- **The spec: `experiments/notes_gen/note_spec_v2.md`.** Read all of it before writing anything. It defines the
  voice, the block types, the inline markup (`**bold**`, `$...$`, `{{fig_id.part|words}}`), the figure rules and the
  output shape. It was written for Class 11; for Class 10 and 12 keep everything the same and change only the reader
  (Class 10: CBSE board; Class 12: CBSE and NEET/JEE). Use `reading_level` `class10-cbse` or `class12-neet`.
- **The reference implementation: `experiments/notes_gen/claude_notes/phy11_ch8/`.** These notes were written by
  hand the same way you will write yours. Copy this structure:
  - `build.py` holds the chapter constants and the block helpers: `P` (para), `D` (definition), `L` (list), `T` (table),
    `F` (figure), `FX` (formula), `EX` (worked example), `DER` (derivation), `TRAP`, `HOOK`, `TIP`, `CHK` (check), and
    `note`, `sub`, `con`.
  - `t84.py` etc. hold one topic each, with blocks grouped per subtopic.
  - `run.py` writes the `.note.json` files.
- **Quality reference:** read one finished note for the subject:
  - Chemistry: `frontend/notes/data/chapters/63b0bfb0-3056-4f6a-99e3-8899694055ee/1.9.note.json`
  - Physics: `frontend/notes/data/chapters/dc50d588-a261-4d0e-a68c-5cff99b7cd20/8.4.note.json`

## Workflow for one chapter

1. **Dump the sources (read-only):**
   ```
   python experiments/notes_gen/claude_notes/dump_sources.py <chapter_id>
   ```
   Use the repo's venv Python (`/home/san/projects/questions_extraction/.venv/bin/python`). It loads Supabase read
   credentials from the main checkout's `.env` (or `QE_ENV=<path>`).

   It writes `experiments/notes_gen/claude_notes/sources/<chapter_id>/<topic>.json` for each topic. Each file has:
   - `topic` (`id`, `number`, `name`);
   - `subtopics` (`key`, `id`, `name`, in teaching order). Use these exactly; the app joins on the ids;
   - `source_text`: the textbook text of the section. **This is the only content source.** Teach all of it, add nothing
     outside it;
   - `figures`: each figure's `fig_id`, `book_ref`, `tool`, `params`, `parts` (the part ids you may link) and `why`
     (what the figure demonstrates when played);
   - `out_path`: where the note goes.

   `_chapter.json` lists the topics and anything skipped. For example, untagged chunks (summary, exercises) are listed
   there; leave exercises out. If a teaching chunk is untagged, put it in the intro of the nearest topic and mention it
   in your report.

   For Class 10 and 12 books the text comes from the tagged `textbook_chunks` ("using textbook_chunks" is printed).
   That's expected.
2. **Write the notes.** Create `experiments/notes_gen/claude_notes/<slug>/`, for example `chem12_ch1/`:
   - `build.py` copied from `phy11_ch8/build.py`, with `CH`, `OUT`, `CHAPTER`, `AUTHOR` and `note()` adapted.
     `AUTHOR = {"kind": "llm", "model": "<your model id>", "mode": "written in session", "spec": "v2 (professional)"}`;
   - one module per topic (or per few topics);
   - a `run.py` that writes each note to its `out_path`.

   Per topic:
   - follow the source text's order;
   - every textbook figure of the section is placed once, right after the first paragraph that explains it;
   - every labelled part is named, explained and linked with `{{fig_id.part|words}}`;
   - the figure caption tells the student what to do with it (Play, slide, tap), taken from the figure's `why`;
   - worked examples in the text become `example` blocks with the arithmetic shown step by step; in **any subject**,
     an example with a calculation (rearranging a formula, multiplying, dividing, cancelling, fraction to decimal,
     long division, HCF/LCM, prime factors) is a solution built with `solved_example`, its calculations as linked
     maths pictures, exactly as in "Maths chapters" below. Powers of 10, decimal addition and subtraction and square
     roots have tools (`sci_notation`, `decimal_column`, `square_root`: see "Science arithmetic" below). Logarithms,
     cube roots, trigonometric values and unit conversions have no tool yet: plain lines, plus a `FIGURE_REQUESTS.md` entry;
   - every subtopic ends with one `check` (2 MCQs plus an `explain` prompt).
3. **Check:**
   ```
   python experiments/notes_gen/claude_notes/check_chapter.py <chapter_id> --fix
   ```
   It runs the structure, figure-parameter, maths-markup, figure-link, completeness and depth checks, and confirms that
   every textbook figure is on its page. `--fix` spreads MCQ answer positions and auto-links part names. It also writes
   the chapter's `manifest.json`. Fix the notes until it reports `0 problems`.

   Don't hand-edit the `.note.json` files: edit your builder modules and rerun `run.py`. Otherwise `--fix` and your
   next build will fight.
4. **Look at it in a browser.** Serve the whole `frontend/` folder (the notes page loads files from `frontend/shared/`
   too, as it does in production):
   ```
   cd frontend && python -m http.server 8000
   # open http://localhost:8000/notes/index.html?chapter=<chapter_id>&topic=<n.m>&src=files
   ```
   Play every figure on the page and make sure the text beside it describes what you see. A screenshot per topic at
   phone width (390 px) helps the owner review.
5. **Report:** for each topic list subtopics, blocks, figures placed, problems left (should be none), and anything you
   were unsure of (untagged chunks, text that looks truncated, figure requests). The owner reviews on a phone and will
   ask Claude to publish a review page.

## Which chapters

Chapters with a figure bank and no notes yet, in suggested order. Start with **Class 12 Solutions** and stop for the
owner's review before doing more.

| Class | Chapter | chapter_id | figures |
|---|---|---|---|
| 12 | Solutions | 74482fa9-7501-42fb-b013-6ca5ea25bb09 | 11 |
| 12 | Electrochemistry | cfeaa112-edac-4c58-896e-53af03b1fcdb | 13 |
| 12 | Chemical Kinetics | a5e52cd5-d78e-4404-a382-e64523ed22a1 | 12 |
| 12 | Haloalkanes and Haloarenes | 341dff38-a4d1-40d3-a1cd-d9ef33ec8fa0 | 7 |
| 12 | Alcohols, Phenols and Ethers | 8e868925-d418-4410-94b1-a7eae8791a5d | 1 |
| 12 | Aldehydes, Ketones and Carboxylic Acids | 226a38d1-21e8-41b8-bf1a-ff73be06e358 | 2 |
| 10 | Chemical Reactions and Equations | a577f55d-af2d-4765-b7cc-366ee56302b9 | 11 |
| 10 | Acids, Bases and Salts | cd323839-6c60-4489-81ef-da9a850fc375 | 10 |
| 10 | Metals and Non-metals | b4731dc6-8d18-4b73-ae58-8c4b83d1cf58 | 13 |
| 11 | Classification of Elements | eb003ad4-1a17-4bdf-a66a-661c02ed2417 | 9 |
| 11 | Chemical Bonding | 89087082-8c54-474e-a7b2-6ecf46e022e2 | 22 |
| 11 | Thermodynamics | 437781cc-2c72-41e0-898a-6485b299668d | 11 |
| 11 | Equilibrium | 6eaad21a-376c-4b2e-a1ff-a59829d25aa2 | 16 |
| 11 | Redox Reactions | 8ccab7ab-5797-40a8-bd10-8f510c3ee743 | 5 |

## Maths chapters

Maths has no figure bank. Instead there are **maths tools**: you place them yourself, with the numbers of the text's
own examples, wherever a calculation or an idea should be seen rather than read. List them with
`node experiments/notes_gen/figtools.js catalog Maths` (each entry says when to use it and what its params are), and
see them played at https://claude.ai/artifact/HFL2EVHvfaTMwuExG7nGGZ and
https://claude.ai/artifact/Q9PG1uL33oKiwcG5xtt34w.

| Tool | Use it for |
|---|---|
| `place_value`, `number_names` | place value; large numbers, Indian/international names |
| `add_sub`, `multiply_model`, `share_divide` | the four operations with blocks, arrays/area, fair sharing beside long division |
| `integer_ops` | adding and subtracting integers (counters, or a walk on the number line) |
| `factor_tree`, `hcf_lcm` | prime factorisation; HCF and LCM from shared primes |
| `fraction_bar` | equivalent fractions; comparing, adding and subtracting fractions |
| `decimal_place`, `long_division` | decimal place value, ×10 and ÷10, comparing decimals; a fraction as a terminating or repeating decimal |
| `ratio_tape`, `double_line` | sharing in a ratio; percentages and proportion |
| `properties` | commutative, associative and distributive properties; why a − b ≠ b − a |
| `equation_steps` | solving an equation or rearranging a formula, simplifying a fraction (terms cross "=", factors cancel) |
| `algebra_tiles` | collecting like terms, expanding brackets, factorising |
| `geometry` | angles, parallel lines, areas of parallelogram, triangle and circle, Pythagoras |
| `mistake` | a common wrong step tested with a picture, next to the right one: use it in a `trap` |
| `sci_notation` | a number as a × 10ⁿ (`{"n": "0.0000058"}`), or a product, quotient, sum or difference in standard form (`{"op": "mul", "a": "5.2e3", "b": "3e-5"}`) |
| `decimal_column` | a sum or difference of decimals in a column with carries and borrows (`{"a": "354.11", "b": "353.23", "op": "sub"}`; a ≥ b for sub) |
| `square_root` | √n squeezed between two squares, digit by digit (`{"n": "19.6", "places": 2}`); a square as an area is `multiply_model` (or `mistake` with case `square_sum`) |
| `trig_value` | Exact special-angle `sin`, `cos`, `tan` and inverse `asin`, `acos`, `atan`: `{"fn":"sin","angle":30}` or `{"fn":"asin","value":"1/2"}`. Only exact special-angle values; `tan` at 90°/270° is undefined and refused. |
| `math_expr` | A fraction, root or power drawn correctly: `{"expr":"-sqrt2/2","label":"cos 135° ="}`, `{"expr":"1/sqrt3"}`, `{"expr":"10^-3"}`. Use it whenever a figure must show p/q or a surd; never type `sqrt2/2` as plain text |
| `formula_sub` | A formula, then the same formula with the given values put in, colour-matched: `{"lhs":"A·B","tokens":["A_x","B_x","+","A_y","B_y"],"vars":[{"sym":"A_x","val":"1","c":0},{"sym":"B_x","val":"1","c":1}, ...]}`. `_` makes a subscript, negative values get brackets, `c` picks the colour (0 blue, 1 amber, 2 purple, 3 red, 4 green; colour by quantity, e.g. all of A blue, all of B amber). **Every step that uses a formula starts with this: formula first, then the values put in, then the arithmetic with the next maths block.** It replaces a sentence like "multiply matching components" |
| `calc_lines` | Arithmetic for Class 11 and 12, written line by line, each line the one above worked one step further: `{"lhs":"R₂","unit":"m","lines":["50 × 1/(1/2)","50 × 2","100"]}`. Numbers, + − × ÷ / and brackets only; every line is checked to have the same value. Use it for substituting, multiplying, cancelling, adding and subtracting. **Do not use bar models, tiles, counters or the boxed equation animation for Class 11 and 12 arithmetic** |
| `frac_div` | A fraction over a fraction or over a number, the step students get wrong: `{"n":"1","d":"1/2","lhs":"R₂/R₁"}`, `{"n":"3/4","d":"5/6"}`, `{"n":"2","d":"1/3"}`. The lower fraction flips, moves up beside the upper one as ×, the numerators multiply and the denominators multiply, then it simplifies; each number keeps its colour. **Always use it for `a/(b/c)`, `(a/b)/(c/d)` or `(a/b)/c`; never write the flip in one line** |
| `derive_steps` | A derivation as a chain of equations (calculus, algebra), each line from the one above with a short operation label, new parts in amber, result boxed green: `{"lines":[{"eq":"\\frac{dv}{dt}=-kv^{2}"},{"eq":"\\frac{dv}{v^{2}}=-k\\,dt","op":"separate"}]}`. LaTeX subset: `\\frac{}{} \\sqrt{} x^{2} x_{1} \\int_{0}^{t} \\ln \\sin`, Greek names, `+ - = ( )`. 2 to 6 lines, 90 characters each. Each line must really follow from the one above |
| `unit_convert` | Unit-factor chains and cancellations in length, time (year = 365 days), speed, mass and energy: `{"value":"36","from":"km/h","to":"m/s"}`. Nonterminating answers remain exact fractions. |

Rules for maths figures:
- A figure block is `{"type": "figure", "fig_id": "<short id>", "tool": "<tool>", "params": {...}, "caption": "..."}`.
  Always put `"at": 0` in `params`: that gives the figure its Play bar. Without it the page shows only the end.
- Use the numbers of the example the paragraph is about (Example 1's 140 goes into `factor_tree {"n": 140}`). Never
  invent a separate example for a figure.
- The caption says what to watch while it plays ("Play: the shared primes meet in the middle; their product is the
  HCF"). It does not restate a rule.
- Worked examples still show their written working step by step. The figure shows why; it does not replace the steps.
- Every worked example with a calculation, in any subject, is a **solution**, played by the solution page's own player inside the notes: the
  question on top, then "Asked", then numbered steps that pin and reveal line by line as the reader scrolls, each
  step's maths picture moving under its lines, then the answer. Build the example block with
  `solved_example(id, CHAPTER, code, n, ex)` from `claude_notes/solved_example.py` (shared by every chapter; its
  docstring has a complete example; wrap it as an `EXS` helper in your build.py like `math10_ch1/build.py`, and see
  `math10_ch1/examples.py` for the nine Real Numbers examples; both are on `codex/notes-math10-real-numbers` until it is merged). `ex` has `problem`, `ask`, `steps` and `model` (the
  answer, a list of written lines). Each step is `(title, items)`: a string is a written line (maths in `$...$`),
  a dict is a moving picture in the format of `experiments/solution_player/explain_tools/maths.json`:
  `{"eq": "4L = 38784", "solve": "L"}`, `{"longdiv": [1, 7]}`, `{"tool": "factor_tree", "params": {"n": 96}}`. Up to
  8 steps, 4 blocks per step. `solved_example` builds and checks the solution with the solution build; a failure stops the build.
  Quick revision and the text edition keep the written lines.
- Link every picture to the written working with `in` and `out`, and write the line BEFORE the picture. `in` is a
  number written in that line (else in the Asked line, else the question): a copy flies from there into the picture.
  `out` is the answer exactly as written inside `$...$` in that line (`"$2^5\\times3$"` for the line
  `"$96=2^5\\times3$"`): the place stays blank until a copy flies back into it from the picture. The answer must be
  what the picture ends with (an equation picture of `5 - x = a/b` ends at `x = 5 - a/b`). Give every number its own
  step: factorising 96 and 404 is two steps, each with its tree. The build refuses an `in` written nowhere and an
  `out` not written exactly so.
- A played example replaces the figure that would have shown the same calculation next to it: do not place both.
- Write fractions as `\dfrac{a}{b}` in running text and `\frac{a}{b}` in display maths, never `a/b`; write
  "$p$ divides $a$" in words, not `p\mid a`.
- Multiplication between numbers is written `×` (or with brackets), never with a dot: `2 × 3 × 5`, not `2·3·5`.
- Maths figures need no `{{fig_id.part|words}}` links; the checker does not ask for them.
- If a maths idea needs a tool that does not exist, or a tool cannot take the textbook's numbers, add an entry to
  `FIGURE_REQUESTS.md` (`<chapter_id> maths: what the note needs`) and carry on.

**Maths chapter to start with: Class 10 Real Numbers** (`cfdcaeb3-6a9e-47f8-a52b-060540f3fa68`, 3 topics; the
exercises are left out as usual). Stop after it for the owner's review. The other maths chapters with textbook text
are Class 10 Polynomials (`3981bc7a-4da4-4947-83ac-759190fca56d`) and Pair of Linear Equations
(`19d712ff-a39b-4aef-a1c7-f4a640113bc0`), and Class 12 Relations and Functions, Inverse Trigonometric Functions and
Matrices. The Class 6–8 books have no textbook text in the database yet, so they cannot be written this way.

## Git

- Branch from `origin/main`: `git switch -c codex/notes-<chapter-slug> origin/main`.
- Commit only your files:
  - `experiments/notes_gen/claude_notes/<slug>/`;
  - `frontend/notes/data/chapters/<chapter_id>/`;
  - entries in `FIGURE_REQUESTS.md`.

  `claude_notes/sources/` is git-ignored (it holds textbook text); never commit it.
- Push your branch; never push to `main` and never deploy.
- Claude works in parallel on the figure tools and on maths tools. Pull `origin/main` before starting each chapter, so
  figure fixes reach you.

## Figure requests

`experiments/notes_gen/FIGURE_REQUESTS.md` is the only file both of us edit. Add one entry per problem:

```
- [ ] <chapter_id> <fig_id> (<book_ref>): what is wrong or missing, and what the note needs it to show.
```

Claude fixes the figure, ticks the entry and pushes to `main`.

## Science arithmetic (physics and chemistry numbers)

`sci_notation`, `decimal_column`, `square_root`, `trig_value` and `unit_convert` are built for the calculations of physics and chemistry examples (they
work in any subject). Numbers are given as plain strings (`"0.0000058"`, `"5.2e3"`) and every digit is exact: nothing is
rounded unless the tool says so (`places`). Use them inside `solved_example` with `in` and `out` like any other maths picture:

- the line first (`"$1.6\\times10^{-19}\\times3\\times10^{8}=4.8\\times10^{-11}$"`), then
  `{"tool": "sci_notation", "params": {"op": "mul", "a": "1.6e-19", "b": "3e8"}, "in": "1.6", "out": "$4.8\\times10^{-11}$"}`;
- `trig_value` keeps the textbook forms (sin 45° = 1/√2, tan 30° = 1/√3: never rationalised to √2/2 or √3/3; inverse inputs accept either spelling). It draws the unit circle, copies the triangle out of it and writes the ratio. Use `fn` with `angle` for direct trig, or `fn` with exact string `value` for inverse trig. Record the exact `compute(params).answer` in the written line; never supply a decimal approximation.
- Fractions and roots: inside figures they are drawn by one shared routine (`F.mathtext`, or the `math_expr` tool for a stand-alone one), so the bar is as wide as the wider part and the root sign has its overline. Do not write `sqrt2/2` or `1/√2` as plain figure text.
- `unit_convert` writes the chain like a textbook: every quantity is a stacked fraction with its number and unit on one line, the chain wraps onto the next row on a phone, and each cancelling pair of units shares a colour and is struck out together. The numbers then cancel in a dashed "Rough work" box (the shared equation engine), apart from the steps, so a learner never mistakes scratch work for the method. Do the same in a solution: rough calculations go in their own labelled rough-work block, never inline with the steps. Supported: km/m/cm/mm; year/day/h/min/s (365-day year); km/h and m/s; t/kg/g; kJ/J. Use `compute(params).answer` and `compute(params).unit` for the matching final line. Nonterminating results are exact fractions, not decimals.
- the answer written in the line must be what the picture ends with (standard form with the number between 1 and 10;
  `compute` gives the exact text: `F.families.sci_notation.compute(params).answer`);
- a decimal sum or difference: `decimal_column`; the product and quotient of the plain numbers stay with `double_line` /
  `long_division`; an equation to rearrange stays with `equation_steps` (which now also scales decimal fractions to whole
  numbers and keeps `0.52 × 0.1` as two numbers).
