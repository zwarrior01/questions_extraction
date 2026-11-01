# Solution recipe format (tested, version 1)

A **recipe** is a short JSON file an author (Codex / ChatGPT) writes for one question. The author does the physics and the
teaching choices. A cheap model (Terra) then **expands** the recipe into the player blocks; our tools draw them with colours,
transitions and diagram links; node and a checker reject anything wrong. The author never types arithmetic lines.

```
recipe.json --check_recipe.py (structure)--> expand.py (Terra writes the working, node validates it, Terra compares answers)
            --> player spec qx-solution 3.2 --> review page
```

Files: `experiments/notes_gen/recipe/` — `expand.py`, `check_recipe.py`, `validate_blocks.js`, `recipes/*.json` (working examples:
`q4_1.json` numerical, `q4_5.json` ratio with trig, `derive_vt.json` calculus, `q4_2.json` conceptual, `cylinder.json`, `range.json`).
**Authors only write recipes and run `check_recipe.py`.** The expander needs the API key; Claude runs it.

## 1. Top level

| Key | Meaning |
|---|---|
| `qid` | `MIPL_Q001` etc. |
| `kind` | `numerical`, `derivation` or `conceptual` |
| `question` | the full question text with the options, plain text |
| `figure` | `{fig, params, caption}`: the one diagram pinned above the steps (same as in a solution spec) |
| `figure_steps` | optional `{given: {...}, find: {...}}`: figure params for those two steps |
| `variables` | the quantities, section 2 |
| `given_lines`, `find_lines` | optional: the Given / Find text written by the author (short, colour-coded, `[[part|word]]` links to the diagram). If absent they are built from the variables |
| `steps` | section 3 |
| `answer` | `{text}`: the final answer as a student should read it, e.g. `"R₂ = 100 m, option (c)"` |

## 2. Variables: the slots the expander fills

```json
{"id":"R1","sym":"R_1","meaning":"first range","val":"50","unit":"m","role":"given","colour":0,"part":"path"}
```

- `sym`: `_` makes a subscript (`A_x`), Greek letters allowed (`θ_1`). **Never use the letter `l`** (it draws as a block): write `L`.
- `role`: `given`, `find` or `derived`. `val` is a number, an exact fraction (`1/2`), `π`, or a root (`sqrt3/2`). Empty for `find`.
- **`colour`: one colour per quantity, the same in every step.** 0 blue, 1 amber, 2 purple, 3 red, 4 green (green is for the thing
  being found / the result). Same physical quantity = same colour everywhere, including in hand-written text lines.
- `part`: the figure part this quantity points at (`vector-1`, `path`, `others` …). Optional.
- Constants such as π or g that you want shown in a formula are variables too (`{"sym":"π","val":"π"}`; `g` with `val` `10` if the question says so).
  Say whether π stays a symbol (answer `12π`) or becomes 3.14 / 22/7 in the answer text.

## 3. Step kinds (about 8 words of text per step; meaning goes in colour and the figure)

Order for a numerical question: Given → Find → Formula → Calculate → Answer. Given and Find are made for you.

```json
{"kind":"formula","latex":"V=\\pi r^2 h","why":"volume of a cylinder"}
{"kind":"calculate","from":"V"}
```
`formula` + `calculate` (one pair): the expander writes a Formula step (the formula, then the same formula with the values dropping in,
colour-matched) and a Calculate step (the arithmetic line by line). Use it for a single-formula question.

```json
{"kind":"work","title":"Launch 1","goal":"find 2θ1 then sin 2θ1","variables":["t1"],
 "gives":[{"sym":"S_1","meaning":"sin 2θ₁","val":"1/2","colour":0}],"figure":{"compare":[45]}}
```
`work`: any step with several blocks. `goal` says what this step alone must show (the expander is told to do nothing else).
`variables`: ids it may use. `gives`: the result this step produces, with the symbol, exact value and colour later steps must use
(the expander refuses a working that ends in a different value). The expander chooses from `formula_sub`, `calc_lines`, `frac_div`,
`trig_value`.

```json
{"kind":"derive","title":"Derive v(t)","chain":[{"eq":"\\frac{dv}{dt}=-kv^{2}"},{"eq":"\\frac{dv}{v^{2}}=-k\\,dt","op":"separate"}, ...]}
```
`derive` (calculus and algebra): 2 to 6 equations, each after the first with an `op` label of up to 14 characters
(`separate`, `integrate`, `limits`, `solve`, `expand`, `differentiate`, `substitute`). Written in a LaTeX subset: `\frac{}{}`, `\sqrt{}`,
`x^{2}`, `x_{1}`, `\int_{lo}^{hi}`, `\ln`, `\sin`, `\cos`, `\tan`, Greek names (`\theta`), `+ - = ( ) /`, `\,` for a thin space. Max 90
characters per line. The new parts of each line are shown in amber; the last line is boxed green. **Terra checks every line follows from the line above**
and that the last line is a correct result; a wrong line stops the build.

```json
{"kind":"claims","title":"Test each option","claims":[
 {"label":"Option 1","text":"Conserved in a process","verdict":"false","reason":"Temperature changes when heated.","figure":{...},"part":"vector-1"}]}
```
`claims` (conceptual questions): `verdict` "true" means **this option is one of the answers the question asks for** (the tick). For "choose the incorrect one" the incorrect options get `true` and the reason says why they are incorrect. One step per option, a coloured tick or cross and a reason of at most 10 words. The pinned diagram
changes per option through `figure` (parameters merged into the base figure for that step only). At least one claim is true.

```json
{"kind":"text","title":"Read the angle","lines":["$\\cos\\theta=\\dfrac{0}{AB}=0$"],"raw_blocks":[ ... ],"result":"θ = 90°","figure":{...}}
```
`text`: author-written lines (max 12 words each, colours with `\textcolor{#2F5BB7}{…}`: blue #2F5BB7, amber #B7791F, purple #7A4FB0, red #C0392B,
green #1E7B4E) and optional ready-made player blocks in `raw_blocks` (e.g. a `trig_value` block with `in` / `out` links). `result` is what the step
concludes, for the answer comparison.

**Every step may carry `figure`: the diagram parameters for that step.** Per-step figure params are not cumulative: repeat what the step still needs.

## 4. Checks (all automatic)

1. `check_recipe.py`: structure, colours 0 to 4, no letter `l`, word limits, `gives` complete, derive chain length.
2. Node validates every maths block with the tools' own validators. `calc_lines` refuses a line whose exact value differs from the first line.
3. Values in a formula must match the variable table; colours must match; every letter in a formula must be a variable; a `gives` value must match the working.
4. Terra compares the working's results with `answer.text` (same value, units, equivalent form: 20/10 = 2, 200 cm/s = 2 m/s).
5. `derive` chains: Terra checks every line.
6. Known gap: a wrong formula chosen by the author passes every check. A human spot-checks a sample.

## 5. What authors must NOT do

- Do not write arithmetic lines, `formula_sub` blocks or `calc_lines`: the expander does.
- Do not use bar models, tiles, counters or the boxed equation animation for Class 11/12 arithmetic.
- Do not run `load`, upload PNGs, or call any API.
- Do not guess a missing diagram or a missing option: hold the question and say why.
