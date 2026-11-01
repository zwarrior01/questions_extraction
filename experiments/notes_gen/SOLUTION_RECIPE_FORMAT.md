# Solution recipe format (draft 1, for review)

Purpose: ChatGPT/Codex writes a short **recipe**. A cheap model (Terra) **expands** it
into the player's blocks. Our tools animate. A checker compares answers.
No formula library. No intermediate arithmetic lines written by the author.

Pipeline: recipe (ChatGPT) -> expand (cheap model, fixed step order) -> existing
checks (calc_lines refuses wrong lines) -> answer compare -> player spec (qx-solution 3.2).

## 1. Top level

```json
{
  "qid": "MIPL_Q001",
  "kind": "numerical | derivation | conceptual",
  "figure": {"fig": "vector_diagram", "params": {}, "caption": ""},
  "variables": [ ... ],
  "steps": [ ... ],
  "answer": {"expr": "90°", "text": "θ = 90°", "option": "C"}
}
```

## 2. Variables (the slots the expander fills)

One entry per quantity. This is what stops values going into the wrong place.

```json
{"id": "u", "sym": "u", "meaning": "initial speed", "val": "20", "unit": "m/s",
 "role": "given | find | derived", "colour": 0, "part": "vector-1"}
```

- `colour` 0 blue, 1 amber, 2 purple, 3 red, 4 green. One colour per quantity, everywhere.
- `part` = the figure part it points at (`[[part|words]]` link). Optional.
- `val` is a number or a simple exact fraction. Symbolic quantities (derivations) leave `val` empty.

## 3. Step kinds

Fixed order for numericals: given, find, formula, calculate, answer.
Each step has at most ~8 words of text. Meaning goes in colour and the figure.

```json
{"kind": "given",   "use": ["u", "k"]}
{"kind": "find",    "use": ["x"]}
{"kind": "formula", "latex": "R=\\frac{u^2\\sin 2\\theta}{g}", "why": "range of a projectile"}
{"kind": "calculate", "from": "R", "note": "put values in, then simplify"}
{"kind": "ratio",   "of": "R2/R1", "latex": "..."}          // ratio of two formulas
{"kind": "verify",  "check": "substitute | dimensions | limit", "note": ""}
```

`calculate` carries NO lines. The expander produces them:
`formula_sub` (formula, then values dropped in) -> `calc_lines` (simplify) ->
`frac_div` (fraction over fraction) -> `trig_value` / `unit_convert` where needed.
Order rule for simplifying: brackets, powers, multiply/divide, add/subtract.

## 4. Derivation steps (calculus; new tool `derive_steps`)

A derivation is a chain of equations, not numbers plugged in.

```json
{"kind": "derive", "title": "velocity from time",
 "chain": [
   {"eq": "dv/dt = -k v^2",            "op": "start"},
   {"eq": "dv/v^2 = -k dt",            "op": "separate"},
   {"eq": "∫_u^v v^-2 dv = -k ∫_0^t dt","op": "integrate"},
   {"eq": "-1/v + 1/u = -k t",         "op": "limits"},
   {"eq": "v = u/(1+k u t)",           "op": "solve", "box": true}
 ]}
```

`op` is a short label shown as a transition tag: start, separate, integrate, limits,
differentiate, substitute, simplify, solve. The tool animates what changed from one
line to the next (moved term, new factor). The checker verifies every line follows
from the line above (symbolic equivalence), so a wrong step is rejected.

## 5. Verify step (new, optional, shown to the student)

- `substitute`: put the answer back into the starting equation and show both sides equal.
- `dimensions`: units of both sides cancelled to the same unit (tool `dim_check`).
- `limit`: a limiting case, e.g. t to infinity gives v to 0, shown on the graph.

## 6. Answer check (no answer key needed)

Decided: the cheap LLM is the checker, not new code. No training needed, a fixed prompt.

1. The expander returns its own final answer.
2. The cheap model compares it with ChatGPT's answer: same value, same units, equivalent
   form (20/10 = 2, 200 cm/s = 2 m/s). It returns `same | different` plus a short reason,
   and the preferred form to display (2 m/s, not 20/10).
3. `different`: send back with both answers. Two mismatches: flag for a human.
4. Free check we already have: `calc_lines` refuses a line whose value differs from the
   line above. It stays as a safety net, no new code.
5. Known gap: a wrong formula chosen by ChatGPT passes all checks. Mitigation: human
   spot-check of a sample, or a stronger model reviewing only the formula choice.

## 7. Conceptual questions (hybrid)

```json
{"kind": "conceptual", "claims": [
  {"label": "(a)", "text": "short claim", "verdict": "true | false", "reason": "<= 8 words", "part": "path"}
]}
```

Diagram stays pinned; each claim is tested with a coloured tick or cross.

## 8. What stays the same

Player, specs 3.2, `formula_sub`, `calc_lines`, `frac_div`, `trig_value`, `unit_convert`.
The expander only writes those blocks.

## 9. Still to build

`derive_steps`, `dim_check`, the expander prompt, the comparer prompt, graph linked to steps.
