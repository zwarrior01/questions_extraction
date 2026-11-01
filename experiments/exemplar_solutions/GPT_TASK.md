# Task for GPT: write the solution procedures, NCERT Exemplar Physics Class 11, Chapter 1 "Units and Measurement"

You write how each question is solved, step by step, the way a good teacher writes it on the board.
You do NOT design pages or pick tools. Later, a script turns each of your files into a solution page (it picks the
figures and animations); a code check runs every line of your working, so the maths must be exactly right.

## Inputs (all on branch `claude/solution-studio`)
- `experiments/exemplar_solutions/questions/units_and_measurement.json`: the 44 questions (2.1 to 2.44) exactly as in the book, with options.
- `experiments/exemplar_solutions/procedures/units_and_measurement/2.1.md`, `2.21.md`, `2.32.md`: three finished examples (an MCQ, a theory question, a numerical). Copy their shape exactly.
- `experiments/solution_studio/SPEC.md`, section "The maths language": how to write maths (plain text, not LaTeX).

## Output
One file per question: `experiments/exemplar_solutions/procedures/units_and_measurement/<number>.md` (for example `2.17.md`).
Work on a new branch `gpt/exemplar-um-procedures` made from `claude/solution-studio`, commit, and push.
Do not change any other file. Work in the book's order. Commit after every 10 questions or so.

## The file format (exactly these headings, in this order; leave out a section that does not apply)
```
---
number: 2.32
type: numerical            (mcq | mcq_multi | short | long | numerical, as in the questions file)
answer: s ≈ 16.2 "cm"      (MCQ: the option letter, e.g. b; mcq_multi: letters, e.g. a, c; otherwise the final result)
---
## Idea
One or two sentences: the physics idea that solves it.

## Given
- r = 31.0 "cm" : radius of the circle
- θ = π/6 : angle at the centre, in radians

## Find
- s : length of the arc

## Formula
s = r θ

## Working
### Arc length = radius × angle (in radians)
s = r θ
= 31.0 × π/6 "cm"
≈ 16.2 "cm"
> Keep 3 significant figures, as in 31.0 cm.

## Answer
s ≈ 16.2 "cm"

## Why not the others
- (a) ... (MCQ only: one line per wrong option, saying what mistake leads to it)

## Points
- (theory: one short sentence per point)

## Compare
| | Quantity A | Quantity B |
|---|---|---|
| Unit | ... | ... |
| Dimensions | ... | ... |

## Picture
In words, what a diagram would help a student see (optional). Do not name tools.
```

## Rules for the working (the code checks these)
1. **Maths in the plain maths language, never LaTeX.** `31.0 × π/6`, `x^2`, `v_1`, `√(2gh)`, `Δl/l`, `[M L T^-2]`. Units in double quotes after the number: `9.8 "m s^-2"`, `16.2 "cm"`.
2. **A `### title` starts each block of working.** The title says what this block finds, in words ("Arc length = radius × angle").
3. **First line of a block is `symbol = formula`**; every next line starts with `=` (or `≈` once you have rounded). **Each line must equal the one before**: the check computes both and fails if they differ (beyond the rounding you show).
4. **One operation per line.** Put the numbers in, then multiply, then divide, then round. Never jump two steps.
5. Every symbol in the working must be in `## Given` (with its value and unit) or be found earlier in the working.
6. A line starting with `- ` inside Working is a reasoning sentence (used for questions like significant figures where there is nothing to compute). A line starting with `> ` is one short remark for that block.
7. Significant figures and rounding: round only at the end and say why in a `> ` line (the rule of the least precise value).
8. Dimensions: write them as `[M L T^-2]`. For dimension questions write one block per side, e.g. `[F] = [M L T^-2]`.
9. MCQ: `answer:` is the letter; `## Answer` repeats the value and says "Option (b)"; `## Why not the others` explains every wrong option.
10. Theory (short / long): `## Idea`, then `## Points` (and `## Compare` when two things are contrasted). Long answers may also have `## Working` for any calculation.
11. Keep sentences short and plain. A Class 11 student must follow every line.

## Check before you push (if you can run code)
```
node experiments/exemplar_solutions/check_procedures.js units_and_measurement
```
It must print `0 with problems`. It names the question and the line that is wrong. If you cannot run code, push anyway: we run it.
