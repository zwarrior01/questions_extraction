"""
"Solve it" records written at generation time (trial, 2026-10-07).

Each generated item may carry a `solve` object: what the question states and why each option is right or wrong.
It holds no computed values. Code (frontend/notes/solve-build.js, run by experiments/solve_db/check_generated.js)
derives the answer from it and builds the student's step-by-step flow, so an item whose record does not reproduce
its key is caught before verification.

Off by default: SOLVE_RECORDS=1 or generate_questions(..., solve_records=True) turns it on. The record travels inside
staged_questions.question_data like every other generated field; nothing in production reads it yet.
"""
import os

SOLVE_RECORD_BLOCK = r"""SOLVE RECORD (MANDATORY: every item gets a `solve` object)
The solve record says only what the question states and WHY each option is right or wrong. Code computes every number
and derives the answer from it; an item whose record does not reproduce its own key is rejected. Never put computed
results in it. Pick the shape by what the item is:

1. Numerical (mcq with numeric options, fib):
   {"kind": "numerical", "given": [{"sym": "u", "value": "72 km/h", "from": "moving at 72 km/h"},
     {"sym": "v", "value": "0 m/s", "from": "brought to rest", "hidden": true}, {"sym": "s", "value": "20 m", "from": "over 20 m"}],
    "find": "a", "answer_as": "magnitude",
    "distractors": [{"option": "<exact text of a wrong option>", "slip": "forgot the 2 in 2as"}]}
   - value: the number and unit exactly as the question gives them (km/h, m/s, m, km, s, h, min, m/s^2). Only values
     the question states or implies; nothing you calculated.
   - from: a VERBATIM substring of question_text. hidden: true when the value is implied by words
     ("from rest", "brought to rest", "dropped" -> 0).
   - Motion symbols: u initial velocity, v final velocity, a acceleration, s displacement, t time
     (v = u + at, s = ut + at^2/2, v^2 = u^2 + 2as, s = (u + v)t/2). Uniform speed: d distance, vs speed, t time (d = vs t) and
     "formulas": ["speed"]. Average speed of a journey: v, D total distance, T total time, "formulas": ["avg_speed"];
     two equal halves at v1 and v2: "formulas": ["avg_speed_half"]. Relative speed: vr, vA, vB,
     "formulas": ["rel_same"] (same direction) or ["rel_opp"] (opposite).
   - Distance in the nth second: sn (displacement in that second), n (a plain number, "value": "3"), u, a
     (s_n = u + a(2n - 1)/2).
   - "formulas" lists EVERY formula the solution uses (e.g. ["speed", "eq3"]); leave it out when only motion
     equations are used.
   - Signs: choose a positive direction and give every value its sign. Thrown up with "upward positive":
     u = 15 m/s, a = -10 m/s^2 (hidden, from the g phrase), landing 20 m below the start: s = -20 m (hidden).
     A retardation of 5 m/s^2 on a body moving forward is a = -5 m/s^2.
   - Two situations or stages: add "case": 1 or 2 to every given, "find": "s@2". A quantity shared between them is a
     link, not a value: {"sym": "a", "case": 2, "same_as": "a@1", "from": "with the same brakes", "hidden": true}.
     Displacement up to a later time uses a second case: u@2 same_as u@1, a@2 same_as a@1, t@2 = the later time.
   - Two quantities the question makes EQUAL are linked with same_as, never left unconnected: at the threshold the
     photon energy equals the work function ({"sym": "W0", "same_as": "En@1"}); the work done lifting a body equals its
     potential energy. In F = ma, F is the NET force: with friction, find it first from the applied force (net_force).
   - One quantity that is a different symbol in two formulas is linked the same way: trains crossing use the relative
     speed as the speed in d = vs t: {"sym": "vs", "same_as": "vr@1", "hidden": true} with "formulas": ["rel_opp", "speed"].
   - A first step that adds two given lengths: "pre": [{"id": "L", "tool": "combine", "params": {"a": "200 m",
     "b": "300 m", "op": "+"}, "label": "L", "say": "the sum of the two lengths"}] and use "$L" as a value.
   - An answer that adds results: "total": {"of": ["d@1", "s@2"], "op": "+", "label": "D", "say": "reaction distance +
     braking distance"} instead of "find" (terms are sym@case results or plain values like "20 m"; a term may repeat:
     up and back down is ["s@1", "s@1", "20 m"]).
   - Position given as a formula in t: {"kind": "numerical", "position": {"x": "t^3 - 6t^2 + 9t", "from": "<phrase>",
     "x_unit": "m", "t_unit": "s"}, "find": "distance" | "displacement" | "v" | "a" | "turn",
     "interval": ["0 s", "4 s"] (distance, displacement) or "at": "2 s" (v, a)}.
   - Angles: {"sym": "th", "value": "30°"} in degrees as the question gives them ("take sin 37° = 0.6" -> "37°").
     th is the angle the formula means: from the horizontal (components, projectiles, angle of elevation), the incline's
     angle, the angle BETWEEN the two forces (resultant), the bank angle, from the straight-across line (river_upstream).
     When the question measures it from another line ("120° with the flow", "with the vertical"), convert it with a
     "pre" combine ({"id": "TH", "tool": "combine", "params": {"a": "120°", "b": "90°", "op": "-"}}) and use "$TH".
     Projectile questions: u is the launch speed; a horizontal throw from a height uses eq2 (vertical) and speed
     (horizontal); a pull F at an angle uses the angle's components (comp_x/comp_y style formulas in the bank).
   - Connected bodies (pulleys, a block pulled by a hanging mass, two blocks on inclines): one case per body,
     "case_word": "body", "case_labels": {"1": "the 3 kg block", "2": "the 5 kg block"}. Give each body's mass (and
     its incline angle th, friction mu) in its own case; link the shared string: {"sym": "Tn", "case": 2, "same_as":
     "Tn@1", "hidden": true, "from": "light string"}, the same for a and g. Pin each body's equation to its case by
     the direction it moves: "formulas": ["body_up@1", "body_down@2"] (body_up/body_down hanging, body_table(_rough)
     on a table, body_incline_up/_down(_rough) on an incline). "find": "a@1" or "Tn@1". Decide which way the system
     moves first (the heavier side goes down); if it does not move, use formula_text.
   - Movable pulley (string fixed at one end, passing under a pulley that carries a block): the block on the movable
     pulley uses body_movable_up/_down (2T), the block on the free end body_free_down/_up/_table; both share Tn and aM
     (aM = the movable block's acceleration; the free block's is 2aM). "find": "aM@2", or "a@1" with
     "formulas": [..., "movable_constraint@1"] (a = 2aM) for the free block's acceleration.
   - A quantity with no number ("masses m and 2m", "at the same angle θ", "identical trajectory" ratio questions):
     {"sym": "m", "case": 2, "cancels": "m", "times": 2, "from": "2m"} (times defaults to 1; the same letter in every
     place it appears). Code solves with two stand-in values and rejects the record if the answer changes. Never invent
     a number for it. Only a quantity the question NAMES without a number cancels; one the physics fixes (the range of
     the first throw, found from u, θ and g) is not a given at all: link it with same_as and let code find it.
   - Every given has a value, a same_as or cancels.
   - answer_as: "magnitude" when the question asks for a size (retardation, distance) and the options are positive.
   - Only when none of the above fits: {"kind": "numerical", "formula_text": "<the relation used>", "given": [...], "find": "<symbol>"}.
   - distractors: for each wrong option, the mistake that produces it ("used km/h as m/s", "forgot to square u").
2. assertion_reason: {"kind": "assertion_reason", "assertion": "...", "reason": "...", "a_true": bool, "r_true": bool,
   "explains": bool, "why": {"a": "why A is true/false", "r": "why R is true/false", "link": "why R does or does not explain A"}}
3. "How many of the following are correct?": {"kind": "statements", "statements": [{"text": "...", "verdict": bool,
   "why": "...", "fix": "<the corrected statement, for false ones>"}]}  (every listed item, in order)
4. Options that are groups ("(i) and (iii)", "A and D"): {"kind": "eliminate", "members": [{"name": "(i)", "text": "...",
   "verdict": bool, "why": "...", "fix": "<for false ones>"}]}  (name exactly as the options write it)
5. Any other single-answer mcq (conceptual, "which is correct", "which is NOT correct", case-based):
   {"kind": "pick_one", "want": true, "judged": [{"option": "<exact option text>", "verdict": bool, "why": "...",
   "fix": "<for false ones>"}]}  one entry per option. verdict = the option, read as an answer to the stem, is TRUE.
   want = false when the stem asks for the incorrect / NOT / false / exception one.
6. mtf: {"kind": "match", "key": {"<left id>": "<exact text of its right_column entry>"}, "notes": {"<left id>": "why"}}
7. tof: {"kind": "tof", "verdict": bool, "why": "...", "fix": "<the corrected statement, when false>"}
8. theory: {"kind": "chain", "links": [{"text": "cause"}, {"text": "... effect"}] (2-5, in order),
   "traps": [{"text": "a common wrong idea", "why": "why it is wrong"}]}
"""


def solve_records_enabled(explicit=None) -> bool:
    if explicit is not None:
        return bool(explicit)
    return os.getenv("SOLVE_RECORDS", "0") == "1"
