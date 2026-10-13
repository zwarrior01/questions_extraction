"""Exp 3 Stage 1: coverage of each construct-map skill by EXISTING components (engine and design scored separately).

Component names (full paths in inventory.md):
  F:<id>     a formula in frontend/notes/math-formulas.js (QXMath.qty.FORMULAS), with its generic slips
  SIM        the two-unknown 'simultaneous' tool and route-finder in frontend/notes/math-route.js
  PLAN       QXMath.solve plans chaining tools (combine, formula) in frontend/notes/math-core.js / math-quantity.js
  MOT        the 'position' tool (polynomial derivatives) in frontend/notes/math-motion.js
  FIG:<tool> compute() of a figure tool in frontend/notes/figures-phys.js (figures.js API)
  SB         frontend/notes/solve-build.js (guided moves; new-number twins; theory kinds statements / assertion_reason / ...)
  V3         experiments/qb_rules/v3 common.py + verify.py (layers 1-2) + realize.py + export.py (domain-agnostic)
  QBG        frontend/notes/qb-generic.js + qb-core.js template engine (MP families)

Engine score (decided before scoring, applied to every skill):
  full     existing code computes the key for the skill's main variants, and the intermediate results every computable
           error operator needs, so an item model adds only parameter choice and one-line error operators (exactly what
           each v3 item model does for UM);
  partial  the key is computable for some variants only, or a needed piece of physics logic is missing (a decision such
           as 'moves or not', a third unknown, a geometry relation, a graph operation);
  none     no existing code computes the key (including skills whose key is a truth value and no proposition bank exists).
Design score:
  full     the v3 item-model machinery (slots + must_not_state, distractors from named errors with anti-cue selection,
           generic cue checks, record checks, uniqueness by construction, guided 'steps', export) can express the
           skill's main item forms in text, which is the representation those forms need;
  partial  a needed representation or archetype is missing (figure or graph inside the item, image options,
           statement bank with stored truth values);
  none     not expressible at all (no skill scored none).
"""

C = {}


def cov(id, e_score, e_comp, e_missing, d_score, d_comp, d_missing, ran, evidence):
    C[id] = {"id": id, "engine": {"score": e_score, "components": e_comp, "missing": e_missing},
             "design": {"score": d_score, "components": d_comp, "missing": d_missing},
             "verified_by_running": ran, "evidence": evidence}


V3 = ["V3 (slots, must_not_state, choose_distractors, generic + record checks, export)"]
BANK = "statement-bank archetype: verified propositions with stored truth values, a reason and a misconception id per false statement (SB theory kinds already derive the key from verdicts, but the verdicts are supplied by whoever writes the record)"
FIGSLOT = "a figure inside the item: v3 Problem and export.to_q_obj have no figure field; figure-consistency checks exist only for the MP builders in qb-core; question-mode renders must pass opts.label because the default aria-label is the tool title and can state the tested formula"

cov("LOM-01", "none", ["FIG:galileo_planes (illustration)", "FIG:train_drop"], "proposition bank (truth values, reasons, misconception ids) for inertia statements",
    "partial", V3 + ["SB theory kinds"], BANK + "; path-choice figure", True,
    "No engine decides truth of inertia statements. SB 'statements' derived 'Two' from three verdicts I supplied (probe_theory.js). A malformed assertion_reason record (verdicts under the wrong field names) built with ok=true and the wrong key 'Both A and R are false'; with a_true/r_true it gave the right key.")
cov("LOM-02", "partial", ["F:body_up", "F:body_down (a = 0)", "FIG:lift_scale"], "a small decision: motion description (direction + speeding/slowing) -> sign of a; comparison-option generator (>, =, <)",
    "full", V3, "", True,
    "body_up with a = 2 gives 720 N and its generic slip 'took ma with the wrong sign' gives 480 N, the velocity-direction misconception (probe_formulas.js). No code turns 'moving down, slowing down' into a sign.")
cov("LOM-03", "full", ["F:newton2", "F:net_force", "F:resultant", "FIG:free_body compute (vector net force, a = F_net/m)"], "nothing essential. Note: error operators are input substitutions (applied for net force, weight for mass)",
    "full", V3, "", True,
    "newton2 a = 3 for F = 12, m = 4 with slips 0.333 and 48; free_body summed three forces on a 30 degree incline to 11.34 N along the slope (a = 2.835 = g(sin - mu cos), my hand value) (probe_formulas.js, probe_figures.js).")
cov("LOM-04", "full", ["FIG:wall_bounce", "FIG:vector_diagram sum (final minus initial momentum as a sum with the initial vector reversed)", "F:momentum"], "nothing essential. Note: the named error operators (scalar subtraction, sin/cos reference, missing 2) are new one-liners",
    "full", V3, "", True,
    "wall_bounce angle 30, u 10, m 0.1 gave |J| = 1.732 = 2mu cos30 (angle from the normal); vector_diagram sums verified on three forces (probe_misc2.js).")
cov("LOM-05", "full", ["F:impulse", "F:impulse_momentum", "F:momentum", "FIG:impulse_catch"], "nothing essential. Note: rebound variant needs the vector change of LOM-04; qualitative 'longer time, smaller force' variant needs the statement bank",
    "full", V3, "statement variant: " + BANK, True,
    "impulse F = 300 N for J = 6, t = 0.02 with slips 0.0033 and 0.12; impulse_catch gave J = 3, 300 N and 30 N for 0.01 s and 0.1 s (my hand values).")
cov("LOM-06", "none", ["FIG:vt_area (one linear v-t segment only)"], "signed area under a piecewise-linear graph (general: also serves v-t and a-t graphs in SL)",
    "partial", V3, "a code-generated graph inside the item (plot spec + " + FIGSLOT + ")", False,
    "Read only: vt_area's parameters are v0, a, t (one straight segment, v kept >= 0); no piecewise or signed-area tool in math-*.js.")
cov("LOM-07", "partial", ["MOT (position: derivative of a polynomial)"], "momentum/force labels (the tool labels results m/s); slope of a p-t graph; vector p(t)",
    "partial", V3, "p-t graph in the item (" + FIGSLOT + ")", True,
    "position tool: d/dt(2t^2 + 3t) at 2 s = 11, reported as 'v = 11 m/s' (probe_misc.js): right number, wrong quantity label.")
cov("LOM-08", "none", [], "mass-flow force F = v dm/dt and per-minute conversions (no formula; registration API of math-formulas.js is not exported, so new formulas need that production file edited or a Python engine)",
    "full", V3, "", True,
    "Searched the formula library by id and name: no thrust, rocket or mass-flow formula (probe_formulas.js).")
cov("LOM-09", "none", [], "interaction model: bodies and interactions -> third-law pairs and balancing pairs (general; the same model can generate free-body diagrams, LOM-14)",
    "partial", V3 + ["SB theory kinds (eliminate / match the columns)"], BANK + "; match-the-columns assembly from stored pairs", False,
    "Read only: no code represents interactions between bodies; free_body takes a hand-given force list.")
cov("LOM-10", "full", ["PLAN: combine + F:newton2"], "",
    "full", V3, "", True,
    "QXMath.solve plan combine(2 kg + 3 kg) -> newton2(a) -> newton2(F on 3 kg) gave 9 N for F = 15 N (probe_contact.js; hand value 9 N).")
cov("LOM-11", "full", ["FIG:recoil", "FIG:vector_diagram sum"], "nothing essential. Note: no momentum-conservation relation in the formula library; three-fragment case only by vector composition",
    "full", V3, "", True,
    "recoil M = 4, m = 0.02, v = 400 gave recoil speed 2 m/s; vector_diagram sum of three 10 N forces at 120 degrees = 0, and of two of them = 10 N at 180 degrees (probe_figures.js, probe_misc2.js).")
cov("LOM-12", "partial", ["PLAN: combine (arithmetic with units)"], "momentum-conservation equation with ground/relative velocity bookkeeping (chapter-specific; Python)",
    "full", V3, "", True,
    "No conservation formula exists (search in probe_formulas.js); only unit-aware arithmetic could be chained.")
cov("LOM-13", "none", [], "proposition bank for system/conservation statements; a = F_ext/M_total is computable by PLAN but is not the skill's core",
    "partial", V3 + ["SB theory kinds"], BANK, False,
    "Read only.")
cov("LOM-14", "none", ["FIG:free_body (draws and sums a GIVEN force list)"], "force-identification model (contacts, strings, fields -> forces with directions) and diagram-mutation error operators (general: any mechanics chapter)",
    "partial", ["FIG:free_body render (question mode hints: false)"] + V3, "image-option archetype (four diagrams), " + FIGSLOT, True,
    "free_body validates and renders both a correct incline diagram and a 'wrong' one (N vertical plus a force along the motion) (probe_misc.js), so diagram operators are just parameter edits. With an unknown force, free_body does not solve it: 'forces without mag are drawn but left out of the sums'. The default aria-label of lift_scale, incline_tilt, banked_road and impulse_catch contains the tested formula; passing opts.label removes it (probe_leak_aria.js).")
cov("LOM-15", "partial", ["FIG:rope_pull (one geometry: weight pulled aside)", "FIG:vector_diagram sum"], "component equilibrium for arbitrary string angles (two unknown tensions); SIM needs registered formulas and none exist for this",
    "full", V3, "", True,
    "rope_pull with F = 0 gave theta 0 and T1 = T2 = 60 N (probe_figures.js); no general two-string solver.")
cov("LOM-16", "full", ["FIG:vector_diagram sum", "F:resultant", "F:resultant_perp"], "",
    "full", V3, "", True,
    "Three 10 N forces at 0/120/240 degrees sum to 0; removing one leaves 10 N at 180 degrees (probe_misc2.js).")
cov("LOM-17", "partial", ["FIG:friction_ramp (N, f_s,max, f_k only)", "FIG:pulley_blocks (moves flag, static friction)", "F:friction"], "a general 'does it move? which friction?' decision for an applied force",
    "full", V3, "", True,
    "friction_ramp with F = 15 and F = 30 returned the same {normal 50, static_max 25, kinetic 20}: it does not decide or return the friction for the given F. pulley_blocks did decide: m1 5 kg, mu 0.5, m2 2 kg -> moves false, friction 20 N (my hand values).")
cov("LOM-18", "full", ["F:normal_pull (its sign slip is the push case)", "F:incline_normal", "F:friction"], "nothing essential. Note: the wall case is a one-liner",
    "full", V3, "", True,
    "normal_pull m 5, F 20 at 30 degrees: 40 N; slips 60 N (push) and 32.68 N (cos for sin) (probe_formulas.js).")
cov("LOM-19", "none", [], "F(theta) = mu m g/(cos theta + mu sin theta) and its minimum (chapter-specific)",
    "full", V3, "", True,
    "Searched the formula library: absent (probe_formulas.js).")
cov("LOM-20", "partial", ["F:incline_acc_friction at theta = 0", "F:eq3", "SB"], "a level-surface deceleration relation a = mu_k g; formulas must be pinned because the route-finder finds a nonsense chain",
    "full", V3, "", True,
    "With formulas pinned, solve-build gave 16 m (u 8, mu 0.2, g 10; hand value 16 m). Unpinned, it gave -16.32 m via mu -> angle_of_repose -> incline_acc -> eq3 (probe_chain.js, probe_chain2.js): the route-finder matches symbols, not physics.")
cov("LOM-21", "partial", ["F:incline_acc_friction", "F:body_incline_up_rough", "F:body_incline_down_rough", "F:incline_force", "F:angle_of_repose", "FIG:incline_tilt (theta_max only)"], "slides-or-not decision and the static friction value; the projected-up case only appears as a generic sign slip",
    "full", V3, "", True,
    "incline_acc_friction at 37 degrees, mu 0.25: 4.0216 m/s^2 with slips 8.015 (sign), 5.99 and 4.514 (sin/cos); incline_tilt mu 0.5 gave theta_max 26.57 degrees but nothing for theta = 20 (probe_formulas.js, probe_figures.js). solve-build twin of a rough-incline record produced four options from these slips (probe_solve.js).")
cov("LOM-22", "partial", ["F:friction", "F:newton2"], "direction-of-relative-motion reasoning (which way friction points)",
    "partial", V3, "direction items are statement/diagram items: " + BANK, False,
    "Read only; a_max = mu_s g is a composition of existing formulas.")
cov("LOM-23", "none", [], "proposition bank for the laws of friction",
    "partial", V3 + ["SB theory kinds"], BANK, True,
    "SB 'statements' built a friction 'how many are correct' item from verdicts I supplied (probe_theory.js); no stored truth exists.")
cov("LOM-24", "none", [], "two-body friction case analysis (together vs slipping), general enough to reuse for any stacked bodies",
    "full", V3, "", False,
    "Read only: no stacked-block logic in formulas, figures or route.")
cov("LOM-25", "full", ["PLAN: combine + F:newton2", "F:body_table", "F:body_table_rough", "SIM"], "nothing essential. Note: three or more blocks only by composition (no single tool)",
    "full", V3, "", True,
    "Two-body string systems verified with SIM (14.4 N, hand 14.4 N); the composition pattern verified for contact forces (probe_contact.js).")
cov("LOM-26", "partial", ["F:atwood_acc", "F:atwood_tension", "F:body_* + SIM", "FIG:pulley_blocks", "FIG:vector_diagram (force on the pulley)"], "direction/at-rest decision for incline-and-hanging systems with friction (pulley_blocks covers table and Atwood only)",
    "full", V3, "", True,
    "SIM on body_table_rough + body_down: a = 2.8, T = 14.4 (hand values); route-finder planned Atwood 5/3 kg -> T 37.5, a 2.5; pulley_blocks reproduced all three including the at-rest case (probe_formulas.js, probe_route.js, probe_figures.js). Generic slips for atwood_acc give 10 and -10 (sign flips), not the real misconceptions.")
cov("LOM-27", "partial", ["F:body_movable_up/down", "F:body_free_*", "F:movable_constraint", "SIM"], "general string-length constraint builder; direction detection (SIM returns a negative a when the assumed direction is wrong)",
    "partial", V3 + ["FIG:pulley_blocks (fixed pulley only)"], "a code-generated figure of the pulley arrangement (" + FIGSLOT + ")", True,
    "SIM body_movable_down (4 kg) + body_free_up (3 kg): aM = -1.25, T = 22.5 N, equal to my hand solution; the negative sign shows the assumed direction was wrong (probe_chain.js).")
cov("LOM-28", "none", [], "tension along a massive rope (one-liner per case)",
    "full", V3, "", False,
    "Read only.")
cov("LOM-29", "partial", ["FIG:spring_block (F = -kx)"], "spring-balance reading logic; no spring formula or k symbol in the formula library",
    "full", V3, "", True,
    "spring_block x 0.05, k 200 gave F_s = -10 N (probe_figures.js). (It also reported 'friction mu m g 1.96 N' using g = 9.8: the tool has no g parameter.)")
cov("LOM-30", "none", [], "instantaneous-acceleration solver (spring forces frozen, string tensions free) for small chains",
    "partial", V3, "the arrangement is usually drawn: " + FIGSLOT, False,
    "Read only.")
cov("LOM-31", "full", ["FIG:lift_scale", "F:body_up", "F:body_down"], "",
    "full", V3, "", True,
    "lift_scale m 60, a 2 -> 720 N; a = -10 -> 0 N (free fall); body_up's sign slip gives 480 N, the velocity-direction misconception (probe_figures.js, probe_formulas.js). probe_v3_reuse.py built a full v3 Problem for a lift item and ran record and cue checks on it.")
cov("LOM-32", "partial", ["FIG:train_drop"], "pendulum in an accelerating vehicle (tan theta = a/g, T = m sqrt(g^2 + a^2)); wedge condition a = g tan theta",
    "full", V3, "", True,
    "train_drop a 2, h 2: lands 0.4 m behind, fall time 0.632 s (my hand values).")
cov("LOM-33", "none", [], "proposition bank: situation -> supplying force",
    "partial", V3 + ["SB theory kinds"], BANK + "; path-choice figure", False,
    "Read only.")
cov("LOM-34", "partial", ["F:centripetal"], "omega form m omega^2 r, rev/min conversion and the friction-limit condition are not in the library",
    "full", V3, "", True,
    "centripetal m 2, v 6, r 3: 24 N with slips 4 (forgot square), 0.0417 and 216 (probe_formulas.js).")
cov("LOM-35", "full", ["FIG:banked_road (level mode)", "F:friction + F:centripetal"], "",
    "full", V3, "", True,
    "banked_road level mu 0.4, R 50: v_max 14.142 = sqrt(mu R g) (probe_figures.js).")
cov("LOM-36", "full", ["F:banking", "F:banking_max", "F:banking_min", "FIG:banked_road (banked mode)"], "nothing essential. Note: the N = mg cos(theta) operator is new",
    "full", V3, "", True,
    "banking r 90, 30 degrees: 22.795 m/s; banking_max with mu 0.2: 28.124 with sign slips 19.59 and 25.04 (the friction-sign misconception); banked_road theta 15, mu 0.2, R 100: v_max 22.236, v_opt 16.369 (my hand values).")
cov("LOM-37", "partial", ["F:banking (same relation tan theta = v^2/(r g))"], "r = L sin(theta), T = mg/cos(theta), period 2 pi sqrt(L cos(theta)/g)",
    "full", V3, "", True,
    "banking formula verified (LOM-36); the conical-pendulum geometry and period are absent (search 'conical' finds only 'banking').")
cov("LOM-38", "partial", ["FIG:vertical_circle (string: least v0, tension at the bottom, slack angle)"], "tension at the top, hump/dip normal force, rod vs string",
    "full", V3, "", True,
    "vertical_circle L 1, v0 7, m 0.5: least v0 7.07, bottom tension 29.5 N, string slack at 165 degrees (matches my hand values: v_top^2 = 9 < gL). Its outputs are display strings keyed by labels, so a generator must parse them.")
