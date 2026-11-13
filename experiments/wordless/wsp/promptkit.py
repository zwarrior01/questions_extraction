"""Build the solver prompt kit: python -m wsp.promptkit  -> prompt/SOLVER_PROMPT.md and prompt/REPAIR_PROMPT.md

The kit is generated from the plan schema rules below, the figure tool manifest (figtools.json) and the worked
examples (prompt/examples/*.json, each checked by the solver before it is written in), so it never drifts from the
code. A model reads SOLVER_PROMPT.md + one question and answers with ONE JSON plan.
"""
import glob
import json
import os

from .cli import MANIFEST, check

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

RULES = r"""# Wordless solution plans (wsp-1): instructions for the solving model

You write a short JSON **plan** for ONE numerical question. You decide WHICH quantities and WHICH equations, in
WHICH order. A program then does everything else: it checks the units of every equation, converts units,
rearranges each equation for its unknown, substitutes the numbers, calculates, rounds, checks the answer and draws
the wordless solution. **Never calculate numbers yourself and never rearrange equations yourself.**

Answer with **only the JSON object** (no text before or after, no code fences).

## The plan

```
{
  "schema": "wsp-1",
  "id": "<the question id you were given>",
  "subject": "physics" | "chemistry" | "maths",
  "question": "<the question text, copied exactly>",
  "unit_mode": "si" | "as_given",
  "quantities": [ ... ],
  "steps": [ ... ],
  "figure": null | {"tool": "<ToolName>", "bind": {"<slot>": "<quantity id>", ...}},
  "options": [ ... ],                 (only for a multiple-choice question)
  "answer_for_options": "<id>"        (only with options)
}
```

### quantities: every quantity the solution uses, each once

| field | meaning |
|---|---|
| `id` | short name used in equations: letters, digits, `_`; starts with a letter (`r1`, `F2`, `rho_w`, `lam`). Not `pi`, not a Python keyword (`lambda` -> `lam`). |
| `symbol` | the LaTeX symbol students see: `r_1`, `F_2`, `\\rho_w`, `\\lambda`, `\\Delta P`, `N_A` (escape backslashes in JSON). |
| `unit` | the textbook unit: `"cm"`, `"m s^-2"`, `"kg m^-3"`, `"N m^-1"`, `"g/mol"`, `"km/h"`, `"Pa s"`, `"Å"`, `"nm"`, `"°C"`, `"J mol^-1"`; `""` for a pure number. Separate units with a space, powers with `^`. |
| `role` | `"given"` (printed in the question), `"constant"` (a known constant or an assumed value NOT printed in the question, e.g. g, h, c, N_A, density of water, atmospheric pressure), `"find"` (asked for), `"intermediate"` (found on the way). |
| `value` | given and constant only: the number as printed, as a string: `"5.0"`, `"1.03e3"`, `"6.022e23"`, `"22/7"`. Keep the printed digits (`"5.0"`, not `"5"`). |
| `quote` | the exact text of the question where the quantity appears, copied character for character (e.g. `"5.0 cm"`, `"g = 9.8 m s⁻²"`). **Required for given**; for a find, quote the words that ask for it; for a constant only if it is printed in the question. |
| `part` | for a question with parts (a), (b): the part letter of a find (`"a"`). |
| `sig_figs` | optional, find only: significant figures for the answer. |
| `allow_negative` | optional, find/intermediate: true if the answer may be negative. |
| `work_unit` | optional, rarely needed: calculate this quantity in this unit instead of SI. Never set it to get an answer in nm, cm, kJ ...: every answer is already shown in its own `unit`. |

A given value printed in a non-SI unit keeps that unit (`"cm"`, `"km/h"`, `"°C"`, `"Å"`, `"g"`, `"kcal"`): the program
converts it. **Never convert units yourself**: no `+ 273`, `* 1000`, `/ 100` in equations (°C is worked in kelvin
automatically, kcal in cal, g in kg). Write `"2%"` as a quantity with unit `"%"`.
If the question says "take π = 22/7", add a constant with `"id": "pi"`, `"value": "22/7"`; otherwise just write `pi` in
equations (never declare it).

### steps: the equations, in solving order

```
{"find": "<id>", "equation": "<one equation>", "law": "<short name>"}     (optional "root": "larger" | "smaller")
```

- `"law"`: the short name of the law or definition the equation is, as the textbook names it (`"Bernoulli"`,
  `"continuity"`, `"area of circle"`, `"ideal gas"`). Leave it out for bookkeeping (a sum, a difference, a total).
  The page shows the student which law each step uses and which later step needs its result.

- Each step finds ONE quantity (a find or an intermediate). Its equation must contain that quantity, and **every
  other quantity in it must already be known** (given, constant, or found in an earlier step).
- Write the equation the way it is written on paper, in any arrangement: `"F1/A1 = F2/A2"`, `"V = pi*r^2*h"`,
  `"P = Pa + rho*g*h"`. The program rearranges it.
- Syntax: quantity ids, numbers, `+ - * /`, `^` for powers, parentheses, `pi`, and the functions `sqrt cbrt sin cos
  tan asin acos atan exp ln log` (`log` is base 10, `ln` is natural). **Always write `*`**: `2*pi*r`, never `2pi r`.
  Angles in degrees can be used directly inside sin/cos/tan when the quantity's unit is `"°"`.
- Every find must be found by some step. Every intermediate must be found by a step before it is used.
- Use only quantities you declared. Do not put numbers in an equation if they are data: declare them.
  Pure numbers that belong to the formula (`2`, `4/3`, `1/2`) are fine.
- If a question asks something that is not a number (e.g. "does this explain ...?"), find the number that answers
  it and stop there.

### unit_mode

`"si"` (physics and chemistry): every value is converted to SI first. `"as_given"` (maths, or when every quantity
of the same kind already has the same unit): keep the question's units.

### options (multiple choice with numerical options)

`"options": [{"label": "a", "value": "20", "unit": "m"}, ...]` with the option values exactly as printed (a ratio
`"9:4"` or `"sqrt(3):sqrt(2)"` is fine; omit `unit` for a pure number). Set `"answer_for_options"` to the find whose
value picks the option. The program picks the matching option.

### figure

Choose the ONE tool below whose description fits the question (use a tool whenever one fits; `"figure": null` only
when none does). The program draws the figure; you only say which of your quantities goes on which part:
- Each slot is a fixed part of the drawing (the wide section, the big piston, the merged drop): put each quantity
  on the part it belongs to. The program checks sizes (wide > narrow, big > small).
- Bind EVERY slot that one of your quantities is (same meaning and same kind of unit as the slot's example unit),
  so every model shows the same labels. If a slot looks free but none of your quantities is that thing, list it in
  `"skip": ["slot", ...]`.
- Bind only one of two slots marked "alternative" (a radius OR a diameter: the one the question gives).

`"figure": {"tool": "Pipe", "bind": {"d1": "dW", "d2": "dN", "ratio": "vr"}, "skip": []}`

"""

REPAIR = r"""# Repairing a wordless solution plan

The program checked your plan and found the problems listed below. Each has a code, where it is, what is wrong
and a hint. Fix ALL of them and answer with the complete corrected plan: only the JSON object, nothing else.
Do not change parts that are not mentioned unless a fix needs it. Never calculate numbers yourself.

Problems:
"""


def catalog():
    lines = ["## Figure tools", ""]
    for name, t in MANIFEST["tools"].items():
        lines.append(f"**{name}**: {t['summary']}  ")
        parts = []
        for slot, sm in t["slots"].items():
            alt = f", alternative to {sm['alt_of']}" if sm.get("alt_of") else ""
            parts.append(f"`{slot}` ({sm['unit'] or 'pure number'}{alt}): {sm['label']}")
        lines.append("slots: " + "; ".join(parts))
        lines.append("")
    return "\n".join(lines)


def examples():
    out = ["## Worked examples (each was checked by the program)", ""]
    for p in sorted(glob.glob(os.path.join(ROOT, "prompt", "examples", "*.json"))):
        plan = json.load(open(p))
        R = check(plan)
        if not R.ok:
            raise SystemExit(f"example {p} does not pass: {R.errors}")
        q = plan["question"]
        out.append(f"### Example: {plan['id']}")
        out.append("")
        out.append(f"Question: {q}")
        out.append("")
        out.append("Plan:")
        out.append("```json")
        out.append(json.dumps(plan, indent=1, ensure_ascii=False))
        out.append("```")
        out.append("")
    return "\n".join(out)


def build():
    kit = RULES + catalog() + "\n" + examples()
    os.makedirs(os.path.join(ROOT, "prompt"), exist_ok=True)
    open(os.path.join(ROOT, "prompt", "SOLVER_PROMPT.md"), "w").write(kit)
    open(os.path.join(ROOT, "prompt", "REPAIR_PROMPT.md"), "w").write(REPAIR)
    return kit


def repair_message(report):
    lines = [REPAIR]
    for i, e in enumerate(report["errors"], 1):
        lines.append(f"{i}. [{e['code']}] {e['where']}: {e['message']}" + (f" Hint: {e['hint']}" if e.get("hint") else ""))
    return "\n".join(lines)


if __name__ == "__main__":
    k = build()
    print(len(k), "characters,", len(k.split()), "words")
