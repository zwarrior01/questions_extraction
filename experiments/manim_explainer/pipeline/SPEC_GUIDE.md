# Video spec guide (for the spec writer)

You write ONE JSON object that describes an explainer video for Class 11-12 / NEET / JEE students.
A program renders it with Manim and a strict checker verifies every equation, so follow the rules exactly.
Audience: an average student who is weak at maths. Never skip arithmetic. One small operation per step.

## Top level
```json
{
  "id": "snake_case_id",
  "kind": "derivation" | "problem",
  "title": "short title",
  "source": {"chapter": "...", "example": "..."},
  "facts":   {"v": "v_0 + a*t"},          // derivation only: definitions steps may rely on (sympy syntax)
  "givens":  [{"sym": "v_0", "tex": "v_0", "value": "20", "unit": "m/s"}],   // problem only; units like "m/s^2" are fine
  "knowns":  {"v_0": 20, "a": -10, "y_0": 25, "T": 5},  // problem only: EVERY symbol used in any step, with its value
  "answers": {"T": 5},                                   // problem only: final answers (also in knowns)
  "beats": [ ... ]
}
```

## Beats (in order)
| type | fields | notes |
|---|---|---|
| `title` | `text`, `caption` | derivations only, opening line |
| `problem` | `lines` (1-3 LaTeX-text lines, `$...$` for maths), `caption`, `givens_caption` | problems only; shows the statement, then the givens bar |
| `visual` | `template`, `params`, `actions[]` | the picture; each action has `do`, optional `args`, `caption` |
| `calc` | `header` (derivation only), `steps[]`, `box_last` (default true), `summary` (title for the full-working panel) | one calc beat per part (a), (b), ... |
| `answer` | `lines` (LaTeX), `caption` | final boxed results |
| `recap` | `lines` (exactly 3 plain-text lines) | |

Problem videos: `problem` → `visual` → one `calc` per part (each with `summary`) → `answer` → `recap`.
Derivation videos: `title` → `visual` → `calc` beats → `answer` → `recap`.

## Calc steps
```json
{"tex": ["T", "=", "\\frac{2\\times", "20", "}{", "10", "}"],
 "sources": {"3": "v_0", "5": "g"},
 "colors": {"0": "result"},
 "note": ["\\text{top: } 2\\times20=40", "40\\div10=4"],
 "focus": [3, 5],
 "caption": "Put the values in.",
 "highlight": "line",
 "check": "concept"}
```
* `tex`: list of LaTeX parts that join into ONE equation (or chain `a = b = c`). Split so every number
  that comes from the givens is its own part. Parts may split inside `\frac{..}{..}`; the joined string must be valid.
* The checker PARSES the joined tex: use only `\frac`, `\tfrac12`, `\times`, `\cdot`, `^`, `\sqrt{}`, `( )`,
  `+ - =`, `\approx`, `\sin \cos \tan` with `30^\circ`. Units only inside `\text{...}`. No `\pm`, `\bar`,
  `\Delta`, words, or `\Rightarrow` in `tex`. Symbol names like `v_0`, `y_0`, `t_1`, `d_2` (one-character subscripts or digits).
* `sources`: part index → given `sym`. That value flies from the givens bar into the slot. Use it on the
  substitution step. The part must contain the given's value text.
* `note`: 1-3 short LaTeX lines (≤ 40 visible characters each) showing HOW the number was obtained:
  `2\\times20=40`, `40\\div10=4`, `20^2=20\\times20=400`. Words go inside `\\text{}`. A line starting with `=`
  continues the line above. Every `a = b` in a note is machine-checked: it must be TRUE.
* `focus`: part indices the note's box surrounds (the new or changed parts).
* `colors`: part index → one of `var coef const corner result bad`. Use `result` for the final answer part.
* `caption`: plain text, ≤ 70 characters per line, at most 2 lines (`\n`). Unicode like v₀, ², θ is fine.
* `highlight`: name of a visual part to flash in the corner thumbnail (see templates).
* `check`: `"concept"` ONLY for a step that is a definition/physical idea, not algebra (e.g. "area = displacement").
* `how`: `"write"` to write the line fresh instead of morphing from the previous one.

Rules for steps
1. One operation per step: substitute, OR evaluate one trig value, OR multiply out, OR divide, ... never two.
   Exception: trivial values (0², 1×x, x+0) are simplified inside the substitution step, never a step of their own.
1b. A note must show arithmetic or the exact rule used (`15^2=225`, `\text{divide both sides by } 40`).
   Never repeat the caption in the note; never write a note like "Use the equation".
2. The first step of a calc beat is the formula with letters. The second step substitutes (use `sources`).
3. Every displayed equation must be mathematically true (problems: true with `knowns`).
4. 4-8 steps per calc beat. End with the answer part coloured `result`. `\approx` lines: round to 2 decimals.
5. Never introduce a symbol that is not in `knowns` (problems).

## Templates (pictures)
### `vt_graph` — velocity-time graph, constant acceleration
params: `v0`, `a`, `T` (numbers for drawing; real values for problems), optional `labels`
{`v0`,`v`,`t`,`rect`,`tri`,`slope_rise`,`slope_run`,`total`,`pos`,`neg`} (LaTeX), optional `x_axis`, `y_axis`.
actions (each once, in this order of use): `axes`, `line`, `slope`, `rect`, `tri`, `total`,
`area_split` (only if the line crosses v=0 between 0 and T: shades the + and − areas).
highlight names: `axes line slope rect tri total area_split`.

### Silent-viewer rule (problems)
The video has NO audio. A student must understand the situation from the picture alone:
* every given value must appear in the picture: as a mark label with its symbol (`y_0=25\\,\\text{m}`),
  a graph label, or a run value (the readout panel shows each run's start position, velocity and a);
* name each run with `label` ("ball", "car at 15 m/s"); mark the important positions (start, top, ground, stop);
* use `point` labels with symbol AND value at key moments (`v=0`, `H=20\\,\\text{m}`, `T=5\\,\\text{s}`).

### Never reveal the answer before it is solved (problems)
The `visual` beat of a problem runs TWICE:
1. At the start (question run): the picture, the given marks and a yellow "To find" box, then the full
   motion plays, but every number that would give an answer away shows "?" (readout values,
   accelerations that are not given, point labels like `H=\,?`). Answer marks stay hidden.
2. At the end (revision replay, after the working, before the answer box): the same motion with every
   value, answer marks appear and each "?" in the To-find box turns into its value.
So:
* write `play`/`point` actions with `caption` for the REPLAY (may state answers) and `q_caption`
  for the QUESTION run (required; must NOT state any answer value, ask instead: "How high? H = ?");
* point labels are written with real values; the renderer masks them in the question run;
* `params.unknowns`: one entry per answer: `{"sym": "H", "tex": "H", "answer": "20\\,\\text{m}", "run": 0}`
  (`run` optional: draws a dashed "?" arrow from that object along its start velocity);
* marks: `"kind": "given"` (green, a given value), `"info"` (white, e.g. ground), or `"answer"` (yellow,
  hidden until the replay). Any mark at a position that equals an answer, or lets the student work it
  out (e.g. a "top = 45 m" mark when H = 45 − 25), MUST be `"answer"`;
* optional `find_caption` on the visual beat: one sentence for the question view.
Colour code everywhere: green = given, yellow = unknown / answer.

### `motion_1d` — dots moving along one straight track with constant acceleration
Shows a live readout panel (t, position, velocity, a for each run) and a velocity arrow on each
object that grows, shrinks and flips direction as it moves.
params:
* `axis`: `"vertical"` (things thrown up/dropped) or `"horizontal"` (cars, trains)
* `range`: `[min, max]` metres shown; MUST contain every position reached during every `play`
* `platform`: optional building height in metres (vertical only)
* `marks`: `[{"value": 25, "label": "25\\,\\text{m}"}]` tick labels on the track
* `runs`: `[{"x0": 25, "v0": 20, "a": -10, "label": "ball"}]` one dot each (real SI values, up/right positive).
  `label` is PLAIN text (no LaTeX). Horizontal objects that brake stay at rest once v = 0 (cars do not reverse);
  set `"stops_at_rest": false` only if the object really turns back.
actions:
* `setup` (draw track and dots)
* `play` with `args` `{"run": 0 or [0,1], "t_from": 0, "t_to": 5}` (animates with a clock)
* `point` with `args` `{"run": 0, "t": 2, "label": "v=0"}` (circle + label at that moment)
highlight names: `setup`, `run0`, `run1`, `clock`, `point0`, `point1`, ...

## Output
Return ONLY the JSON object. No markdown fences, no comments.
