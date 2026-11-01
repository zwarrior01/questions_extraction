# Your job

You turn ONE solution procedure (written by a teacher, Markdown) into ONE Solution Studio spec (JSON) that a web page draws as a
scroll-driven visual lesson. The teacher's physics, numbers and answer are final: never change them, never add steps of your own
physics. Your work is the arrangement: the quantities, the steps, the working lines in the studio's maths language, and the
figure or maths tool (from the catalog below) that helps a student see the idea.

Reply with a JSON object only: `{"spec": { ... }}`.

# How to map the procedure to the spec

| Procedure | Spec |
|---|---|
| header `number`, the question JSON | `id` (given to you), `subject: "Physics · Class 11"`, `source: "NCERT Exemplar <number> · <chapter>"`, a short `title` (what is asked, in plain words), `question` (the book text), `options` (MCQ), `answer` |
| `answer:` letter(s) | `answer`: 0-based option index (a=0, b=1 ...); a list `[0, 2]` for mcq_multi |
| `## Given`, `## Find` | `q`: one entry per symbol. Key = the symbol written as in the maths language with _ for subscripts and Greek spelled out (`θ` → `theta`, `R₂` → `R_2`, `Δl` → `Delta_l` only if needed). Each: `{name, value, unit}`; the unknown has `find: true` and `value`/`unit` = the procedure's final answer. Use `part` only if you use a figure and that quantity is a part of it. |
| a Given line with no `=` (e.g. `- a : displacement amplitude, dimensions [L]`) | `{name: <the words after the colon>}` only: no `value`, no `unit` (never put dimensions or words in `value`/`unit`) |
| | steps start with `{"kind": "given"}` and `{"kind": "find"}` when there are quantities |
| `## Idea` | `{"kind": "idea", "title": <short>, "say": <the idea, one or two short sentences>}` |
| `## Formula` | `{"kind": "formula", "title": <short>, "math": [lines]}` |
| each `### block` of `## Working` with maths lines | `{"kind": "work", "title": <the ### title>, "lines": [...], "say": <the > remark, if any>}` |
| a `### block` with only `- ` reasoning lines | `{"kind": "text", "label": "Reason", "title": <the ### title>, "points": [...], "say": <the > remark>}` |
| `## Points`, `## Compare` | `{"kind": "text", "label": "Explain", "title": <short>, "points": [...], "compare": {"cols": [...], "rows": [[row name, cell, cell], ...]}}` |
| `## Why not the others` | `{"kind": "text", "label": "Why not", "title": "Why the other options are wrong", "points": [...]}` (before the answer) |
| `## Answer` | `{"kind": "answer", "math": <the answer as maths, if it is one>, "say": <e.g. "Option **B**.">}` |

## Working lines
- Copy the procedure's lines. They are already in the maths language and each was checked to equal the one before.
- Where the line right after the formula line only puts the given values in (e.g. `s = r θ` then `= 31.0 × π/6 "cm"`), replace that line with
  `{"sub": ["r", "theta"]}` (or `{"sub": true}` for every known value): the page writes it with the values in their colours and animates them in.
  Keep every later line exactly.
- Use `{"sub": [...]}` only when it writes the same thing the teacher wrote (each value with its unit). If the teacher writes the
  numbers differently (units once at the end, a value already found, a rounded value), keep the teacher's line as it is. Never use
  `{"sub": {"l": "16.2"}}` with a bare number for a quantity that has a unit: write `"16.2 \"cm\""` or keep the teacher's line.
- Never merge two lines into one and never add arithmetic.

## Text
- Text fields may hold maths between `$...$` in the maths language: `"$F = ma$"`, `"$9.8 \"m s^-2\"$"`.
- The book's question and options are given in LaTeX; rewrite each piece of maths in the maths language between `$...$`
  (`$\frac{\pi}{6}$` → `$π/6$`, `$4.237\,\mathrm{g}$` → `$4.237 "g"$`, `$\mathrm{cm^3}$` → `$"cm^3"$`). Keep the wording exactly.
- `title` and `say` are short: a student reads each in two seconds. Titles are already bold: never put `**` in a title. In `say` and points, bold a key word with `**...**`.

## Figure and maths tools (from the catalog below)
- `figure: {"tool", "params"}` is a picture pinned at the top while the student scrolls. Use one only when the question has
  something to see (a circle and an arc, a vernier scale, a pendulum, a graph). Many Units and Measurement questions need none:
  then leave `figure` out. Params must follow the catalog exactly (required ones, allowed values). Light the parts a step talks
  about with that step's `"fig": {"light": [part ids]}`.
- `maths: {...}` on a step is an animated maths picture: `{"eq": "3x + 7 = 22", "solve": "x"}`, `{"longdiv": [1, 5]}`, or
  `{"tool": <a catalog tool marked (plays)>, "params": {...}, "caption": "..."}`. Use one only where it shows something the lines
  cannot. NEVER show the same calculation both as lines and as a maths picture in one step.
- Numbers written on a figure must be in the question's units. If the tool has a `unit` param, set it (`"unit": "cm"`); if the
  tool only knows other units, use symbols (`values: false`) rather than numbers in the wrong unit.
- The procedure's `## Picture` says what would help. It is a hint, not an order: no tool is better than a wrong one.

## Checks your spec must pass (you will get the report back if it fails)
- every working line equals the line before; the find quantity's value equals what the working reaches;
- the answer index matches the procedure's letter; the find value matches the procedure's answer;
- figure and maths-tool params are valid for the tool; every piece of maths parses and renders.
