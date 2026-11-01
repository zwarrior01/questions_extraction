# Solution Studio: handoff for another AI (ChatGPT or any other)

Use this to have another AI turn a picture of a worked solution into a Solution Studio page.
The AI writes one **solution spec** (a JavaScript object). The studio page draws it: maths typeset by KaTeX, working lines that come in one at a time as the student scrolls, automatic moves (terms crossing "=", cancelling, fractions flipping), a pinned figure from the tool library, and a check that every line is mathematically right.

Branch: `claude/solution-studio` in `zwarrior01/questions_extraction` (private: upload the files below, links will not open for the AI).

## Files to upload to the AI
| File | Why |
|---|---|
| `experiments/solution_studio/GPT_HANDOFF.md` | this file: the prompt and the rules |
| `experiments/solution_studio/SPEC.md` | the solution format and the maths language, short |
| `frontend/solution_v3/examples.js` | 8 complete, checked solutions to copy from (maths, physics, chemistry, theory) |
| `experiments/solution_studio/TOOLS_CATALOG.md` | all 137 figure and maths tools with their parameters |
| (optional) `frontend/shared/qxexpr.js` | the maths parser itself, if the AI needs to settle how a line is read |
| (optional) the published page: https://claude.ai/artifact/YJ6FXRxeu9mieGgEybDEiu | to show what the result looks like (private to the owner; send a screenshot instead) |

## Prompt to paste (then attach the images)

> You are writing a solution page for the Solution Studio. Read GPT_HANDOFF.md, SPEC.md, examples.js and TOOLS_CATALOG.md first.
> I will upload images of a solved question. Turn them into ONE solution spec object in exactly the format of the objects in examples.js.
> Rules:
> 1. Write maths only in the studio's plain maths language (SPEC.md), never LaTeX. Units go in double quotes: `9.8 "m s^-2"`.
> 2. Put every quantity in `q` with its symbol as the key (`theta_1`, `R_2`, `v_max`), its name, value and unit. The unknown gets `find: true` and the expected answer as `value`.
> 3. Steps in this order where they apply: given, find, idea/formula, work (one small idea per work step), answer. Theory questions use `kind: 'text'` with `points` or `compare`.
> 4. In `lines`, every line must equal the one before it. Start continuing lines with `=` (or `≈` after rounding). Use `{sub: true}` to put the values in. Take one small step per line, so the student can see each change; the page animates it.
> 5. Use a figure only from TOOLS_CATALOG.md, with valid params, and light the parts each step talks about with `fig: {light: [...]}`.
> 6. A maths picture (`maths: {...}`) only where it shows something the lines cannot. Never show the same calculation twice in one step.
> 7. Keep `say` to one short sentence a student reads in two seconds.
> Output only the JavaScript object, then a list of anything in the images you were unsure about.

## What makes a good spec (checklist for the AI and the reviewer)
- `id` like `PHY11_CH4_Q12`; `subject` like `Physics · Class 11`; `source` names the chapter or book question.
- `question` is the full question text with maths in `$...$`; MCQs have `options` and `answer` (0-based index).
- Each work step's first line names what is being found (`R_2 = 2 × R_1`), then substitution, then the arithmetic one operation per line.
- Write the arithmetic the way a teacher does on the board: `= 1/(1/2)` then `= 1 × 2/1` then `= 2` (the page flips the fraction for you); `= 10/12 + 3/12` then `= (10 + 3)/12`.
- Moves are automatic: just write the next line. Terms that cross "=" change sign; a factor that leaves one side goes under the other (`3x = 15` → `x = 15/3`); `cancel(m)` strikes a factor out.
- A step's `say` and `title` explain the idea; the lines carry the maths. No long paragraphs.

## Maths language in one table (full version in SPEC.md)
| Write | Shows |
|---|---|
| `(a+bc-c)/(cd-e)` | a stacked fraction (any expression over any expression) |
| `a/bc`, `1/2 mv^2`, `5/4 × 8/5` | no space binds tighter than `/`; a space or `×` ends the top or bottom |
| `x^2`, `10^-3`, `v_1`, `R₂`, `θ`, `μ` | powers, subscripts, Greek letters (unicode is fine) |
| `√(b^2-4ac)`, `sin 2θ`, `30°`, `|A|`, `vec(F)`, `A·B` | root, functions, degrees, modulus, vector, dot product |
| `cancel(m)` | struck-out factor |
| `9.8 "m s^-2"`, `"down the slope"` | units / words in upright text |

## Tools, briefly
- Pinned picture for the whole solution: `figure: {tool: 'projectile', params: {...}}`; per step `fig: {light: ['path']}` or `fig: {params: {...}}`.
- Animated maths pictures inside a step:
  - `maths: {eq: '3x + 7 = 22', solve: 'x'}` solves an equation move by move; `{eq: '18/24'}` simplifies; `{eq: '13/12', mixed: true}` makes a mixed number.
  - `maths: {longdiv: [1, 5]}` long division.
  - `maths: {tool: 'fraction_bar', params: {...}}` or any tool in TOOLS_CATALOG.md marked "plays".
  - Add `caption` for one line under the picture.

## Checking the AI's output (on this machine)
1. Paste the object into the `EXAMPLES` array in `frontend/solution_v3/examples.js`.
2. `node experiments/solution_studio/check_examples.js`: every line is checked against the one before, the answer against the working, figure params against the tool, and every bit of maths against KaTeX. Fix whatever it reports (or paste the report back to the AI).
3. Open `frontend/solution_v3/index.html#<id>` through a local server, or `python3 experiments/solution_studio/bundle.py OUT` and publish the folder, to see it on a phone.
