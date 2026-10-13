"""Coverage audit of the 68 Physics rules (UM, SL, MP): engine coverage and question-design coverage, scored separately.

    python build.py   -> coverage_68.json, coverage_68.md

The judgements are written below as data, one entry per rule. Probes that support them are in scratch/ (throwaway
scripts that only read existing code). No LLM calls, no stored question text was read.
"""
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
RULES = json.loads((HERE.parents[1] / "rules" / "physics_rules.json").read_text())["rules"]

# Short names for components (full paths in the .md legend)
KB = "v3/kb.py (Q table, solve_exponents)"
COMMON = "v3/common.py (choose_distractors, num_tex)"
VER = "v3/verify.py generic_checks"
QBG = "qb-generic.js (qx-qb-template/v2 chain: formula|product|sum|convert)"
QBC = "qb-core.js (concept_choice va_dir, checkInstance)"
FQ = "math-quantity.js FORMULAS"
FF = "math-formulas.js"
ROUTE = "math-route.js (route, simultaneous)"
MOT = "math-motion.js (position tool, QXMath.poly)"
REF = "experiments/qb/reference.py"
FIG = "figures-phys.js"
SB = "solve-build.js (theory kinds, slips, twin)"

PROBE_K = "scratch/probe_kinematics.js"
PROBE_V = "scratch/probe_vectors.js"
PROBE_M = "scratch/probe_misc.js"
PROBE_KB = "scratch/probe_kb.py"
PROBE_U = "scratch/probe_units.js"
PROBE_F = "scratch/probe_figures.js"
MP_RUN = "ran experiments/qb/build_pool.js --check (byte-identical) and reference.py (all instances and hand cases agree); scratch/mp_instances.js printed a seed-3 instance per variant"
V3_RUN = "ran v3/test_models.py: every variant generates, keys re-derived, options distinct (all ok); kb.validate() none"

E, D = "engine", "design"


def r(rule_id, e_score, family, comps, e_note, d_score, missing, d_note, ran, evidence):
    return {"rule_id": rule_id,
            "engine": {"score": e_score, "family": family, "components": comps, "note": e_note},
            "design": {"score": d_score, "missing": missing, "note": d_note},
            "verified_by_running": ran, "evidence": evidence}


DIM = "dimension-vector algebra"
PREC = "decimal precision and rounding"
UNC = "uncertainty propagation"
MEAS = "measurement data models (statistics, simulated readings)"
FACT = "curated fact tables (classification)"
ANG = "angle units and small-angle geometry"
K1 = "1-D kinematics (formula chains, phases, two bodies, events)"
CALC = "calculus on motion functions"
GRAPH = "motion graphs (construct, read, areas, admissibility)"
STATE = "kinematic state at an instant (signs and directions of v, a)"
VEC = "2-D vector algebra"
K2 = "2-D kinematics and projectiles"
CIRC = "circular kinematics"
PURSUIT = "pursuit by symmetry (ODE)"
PROP = "propositions / assertion-reason"

ENTRIES = [
    # ------------------------------------------------------------------ Units and Measurements
    r("PHY-UM-01", "small", FACT, [KB],
      "Needs a curated table of the 7 SI base quantities and their units. kb.Q has dimensions but no base/derived flag, and dimensions alone misclassify (the probe lists frequency, angular velocity and velocity gradient as single-base-dimension quantities). Correctness then rests on the table, which is definitional and checkable once.",
      "configurable", "A selection item model on a base-quantity/unit table (the dim_equiv selection archetype with a new truth source). The distractors mix units with quantities, for example 'kelvin' offered as a quantity.",
      "It is L1 recall, so withholding is trivial and the test is thin. The quantity-vs-unit misconception gives real distractors. A form-cue risk exists: options that are units look different from options that are quantities, which G2 in verify.py would flag.",
      True, f"{PROBE_KB}: single-base-dimension list != SI base quantities"),
    r("PHY-UM-02", "exists", DIM, [KB, "v3/models/dim_equiv.py"],
      "Truth comes from kb dimension vectors.",
      "exists", "", "dim_equiv (same / not_same). Its false pairs are chosen for name similarity, which is the rule's misconception. Evaluated in v3.",
      True, V3_RUN),
    r("PHY-UM-03", "exists", DIM, [KB, "v3/models/unit_sys.py"],
      "n2 = n1 * prod(u1/u2)^d, exact fractions.",
      "exists", "", "unit_sys forward variant. Its error operators are inverted ratios and ignored powers, which is the rule's misconception. Caveat: the systems are hypothetical ('0.5 kg, 20 cm, 2 s'). Real named systems (CGS, km/h, astronomical units) would be new data. Evaluated in v3.",
      True, V3_RUN),
    r("PHY-UM-04", "small", ANG, [FQ, FF, f"{FIG} angle_measure"],
      "deg->rad conversion works. No arc-length (s = r*theta), parallax-distance or small-angle formula is declared anywhere, and arcsec, AU and light-year are not units the converter knows (probe). Adding these is a few 'mono' formula declarations plus unit entries.",
      "configurable", "A qx-qb-template family (chain: convert + new formula) or a v3 model. The error operators would be: degrees used as radians, diameter for radius, a missed arcsec conversion.",
      "A text form tests the skill and the angle_measure figure is illustrative. The rule also asks for 'uncertainty bounds' (small-angle error), which is not designed and not obviously gradeable.",
      True, f"{PROBE_U}: 1 deg->rad ok; arcsec, AU, ly not parsed; grep finds no arc/parallax formula"),
    r("PHY-UM-05", "exists", PREC, ["v3/models/sigfig.py (sf, round_sf)"],
      "sf() counts significant figures of a Decimal.",
      "configurable", "A counting/zero-placement variant whose error operators are the rule's misconception (leading zeros counted, trailing decimal zeros dropped, ambiguous trailing integer zeros).",
      "The evaluated sigfig model tests the arithmetic precision rules (products, sums, mixed). It deliberately designs out trailing-zero integers, and none of its operators is 'all zeros significant'. So it covers the rule's topic but not its micro-skill or misconception. The same archetype extends easily.",
      True, V3_RUN + "; read sigfig.py SETUPS and operators"),
    r("PHY-UM-06", "small", PREC, ["v3/models/sigfig.py (round_sf, is_tie)", "decimal.ROUND_HALF_UP"],
      "Tie detection exists (is_tie) and Python's decimal module provides both conventions. Only a half-up operator is needed.",
      "configurable", "Tie-case setups plus a half-up versus half-even operator in the sigfig archetype.",
      "Construct conflict: the rule says 'apply STATED rounding method', and stating the method is the tested knowledge (v3 REPORT: the rule only yields reading-comprehension items). The usable design tests the textbook's tie rule without naming it, which departs from the rule text.",
      True, f"{PROBE_KB}: round_sf(2.45,2)=2.4 (half-even), half-up gives 2.5, is_tie True"),
    r("PHY-UM-07", "new", MEAS, [f"{FIG} target_shots (illustration only)"],
      "No code anywhere computes mean, deviation, mean absolute error or bias from repeated readings. The code needed is tiny (stdlib statistics plus a generator of readings with a set bias and spread), but no component exists to extend.",
      "new design", "A data-table representation of readings, and a categorical answer (accurate/precise/both/neither) decided by a stated numeric criterion against a reference value.",
      "No archetype has a categorical verdict computed from data with a threshold. The threshold must be stated without revealing the concept. A numeric sub-variant (which set has the smaller mean absolute error) would be configurable.",
      False, "grep for mean/deviation in v3, qb and solve code: none; target_shots rendered in " + PROBE_F),
    r("PHY-UM-08", "new", MEAS, [f"{FIG} vernier_caliper/screw_gauge (zero error drawn)"],
      "Needs a reading simulator (true value + zero offset + random scatter) whose injected error type is known by construction, plus zero-error correction arithmetic. The figures draw zero errors, but no solver exposes the corrected reading or classifies the error.",
      "new design", "An instrument figure (or reading table) as the stimulus, bound to instance data and checked for consistency. The answer is categorical (systematic/random; correct by subtraction or by repetition).",
      "Cause-based classification (parallax, temperature drift) would need a curated table and is partly judgement.",
      False, f"read vernier_caliper/screw_gauge params; rendered vernier with zero_error in {PROBE_F}"),
    r("PHY-UM-09", "exists", UNC, ["v3/models/abs_unc.py"],
      "Exact fractions; the operators include 'subtract errors when subtracting'.",
      "exists", "", "abs_unc (abs, multiplier, pct_difference). It names the rule's misconception. Evaluated in v3.",
      True, V3_RUN),
    r("PHY-UM-10", "exists", UNC, ["v3/models/err_prop.py"],
      "Relative-error algebra.",
      "exists", "", "err_prop (percent, absolute, dominant, budget). Gap: the rule's named misconception 'adding absolute errors for products' is not one of _errors()' operators (no_powers, quadrature, signed, power_squared, largest_only); adding it is a one-line operator. Evaluated in v3.",
      True, V3_RUN + "; read err_prop._errors"),
    r("PHY-UM-11", "exists", UNC, ["v3/models/err_prop.py"],
      "Log-derivative weights |p|.",
      "exists", "", "err_prop relative variant. 'Omitting exponent multipliers' is the no_powers operator. Evaluated in v3.",
      True, V3_RUN),
    r("PHY-UM-12", "small", PREC, [COMMON],
      "Order of magnitude is a few lines on top of num_tex/sig (mantissa and exponent), given a stated boundary (sqrt(10) or 5). No component implements it today.",
      "configurable", "A numeric MCQ in the v3 archetype. Operators: exponent read as order, boundary misapplied, wrong rounding.",
      "Same construct conflict as UM-06: the rule says 'specify rounding criterion', and the criterion is the tested knowledge. Real-world estimation inputs (sizes, masses of objects) need curated facts, and their tolerance is judgement.",
      False, "grep for order-of-magnitude code in v3, qb and notes: none"),
    r("PHY-UM-13", "exists", DIM, [KB, "v3/models/dim_power.py"],
      "solve_exponents with exact Gauss-Jordan.",
      "exists", "", "dim_power at L2. Operators wrong_dim, sign_T and swap match 'misassigning powers'. Evaluated in v3.",
      True, V3_RUN),
    r("PHY-UM-14", "exists", DIM, [KB, "v3/models/dim_const.py"],
      "Term-by-term dimensions are hand-coded per form.",
      "exists", "", "dim_const lin_quad, shift_recip and quad_over (held out in v3: 6/6). The one_term operator is the rule's misconception. Limit: there is a fixed list of forms, not a general expression checker.",
      True, V3_RUN),
    r("PHY-UM-15", "exists", DIM, [KB, "v3/models/dim_const.py"],
      "", "exists", "", "dim_const exp_decay, sine and wave. The arg_dimensional operator is the rule's misconception. Evaluated in v3.",
      True, V3_RUN),
    r("PHY-UM-16", "exists", DIM, [KB, "v3/models/dim_power.py"],
      "Coupled systems are detected (block sizes).",
      "exists", "", "dim_power at L3-L4. Gap: the rule's misconception 'dimensional analysis gives the numerical coefficient' is not an operator; it would need an option carrying a constant. Evaluated in v3.",
      True, V3_RUN),
    r("PHY-UM-17", "exists", DIM, [KB],
      "solve_exponents expresses a quantity in a new basis: energy in (F, v, T) = (1,1,1); Planck length from (G, h, c) = (1/2, 1/2, -3/2). A singular basis is rejected, but reported as 'inconsistent' or 'underdetermined' with no explicit rank. That should be fixed before items cite the reason.",
      "configurable", "dim_power with the new basis as factors (an exponent-tuple answer). A selection variant ('which set cannot serve as fundamental units') would reuse the dim_equiv selection pattern with a rank check.",
      "v3 REPORT lists UM-17 as needing a different item model, but the archetype fits: the answer is an exponent tuple, already used with convergence (majority-answer) cue checks.",
      True, f"{PROBE_KB}: (F,v,T) and (G,h,c) bases solved; (F,m,a) singular -> 'inconsistent'"),
    r("PHY-UM-18", "exists", DIM, [KB, "v3/models/unit_sys.py"],
      "", "exists", "", "unit_sys reverse and base_unit (L4, root). The inverted operator is the rule's misconception. Evaluated in v3.",
      True, V3_RUN),
    r("PHY-UM-19", "small", DIM, [KB, "v3/models/dim_const.py (fixed forms)"],
      "The computable core: given candidate formulas that differ by dimensionless factors, swapped trig functions or extra same-dimension terms, kb shows which ones dimensional analysis cannot rule out. This needs a small expression-to-dimension evaluator (only fixed forms exist). The assertion-reason truths about the method's scope are general statements, not computed.",
      "new design", "A 'cannot be ruled out by dimensions' multi-candidate pattern, or a verified-proposition assertion-reason archetype. Neither exists.",
      "solve-build.js has an assertion_reason format, but its verdicts are LLM-written. Only the multi-candidate variant has a code-owned key.",
      False, "read dim_const forms and solve-build theory kinds; no candidate-expression checker exists"),
    r("PHY-UM-20", "small", DIM, [KB],
      "kb has K, I and N bases, but no electrical or thermal constants or quantities (permittivity, permeability, Boltzmann constant, charge, resistance, capacitance, fields), per the probe. Adding them is data, plus validated relations.",
      "configurable", "dim_power, dim_const or dim_equiv with cross-domain kb entries and relations. The defining law must be supplied in the stem when it lies outside Class 11.",
      "The rule says 'verify the question is solvable from supplied or prerequisite facts'. That is a must_state entry per item, already supported.",
      True, f"{PROBE_KB}: 8 cross-domain quantities absent from kb.Q"),

    # ------------------------------------------------------------------ Motion in a Straight Line
    r("PHY-SL-01", "exists", K1, [MOT, QBG],
      "The position tool returns distance and displacement over an interval from a polynomial x(t), splitting at turning points. An itinerary of legs is a signed 'sum' chain.",
      "configurable", "A new qx-qb-template family (itinerary legs; mistake: net displacement reported as the distance, or the reverse).",
      "No 1-D family exists (MP COVERAGE lists DISP-2D as deferred). The motion diagram is illustrative; the text form tests the skill.",
      True, f"{PROBE_K}: x=t^3-6t^2+9t on [0,4]: distance 12 m, displacement 4 m"),
    r("PHY-SL-02", "exists", STATE, [MOT],
      "For a code-built motion, v, a and the turning time are computed (v=0 with a != 0 at the turn). Truth of instance-specific claims is computable. General claims need a counterexample from such a motion.",
      "new design", "A statement-judgement archetype whose truths are evaluated on a code-generated motion (counterexample search). va_dir's direction choices are the nearest pattern but are hard-coded to projectile/UCM.",
      "The rule's representation is text and its misconception is propositional ('zero velocity implies zero acceleration'). Generating statements that are not trivially worded needs care.",
      True, f"{PROBE_K}: turn at t=1 s; a(2 s)=0, v(2 s)=-3"),
    r("PHY-SL-03", "small", STATE, [QBC, MOT],
      "Speed increases or decreases with sign(v*a); va_dir applies this rule for projectile/UCM. A 1-D motionAt case is a few lines in qb-core.",
      "configurable", "A new 1-D variant in va_dir (concept_choice). generateConcept/motionAt are hard-coded per variant, so this is small code, not JSON.",
      "Varying the axis orientation and sign convention is a parameter. A graph form would be a new design, but the representation allows text.",
      False, "read qb-core generateConcept/motionAt; va_dir pools agree with reference.py"),
    r("PHY-SL-04", "exists", K1, [FQ + " avg_speed, avg_speed_half"],
      "The formula 'confusions' already include the arithmetic mean (v1+v2)/2.",
      "configurable", "A qx-qb-template family (equal distances vs equal times; mistake: arithmetic mean).",
      "", True, f"{PROBE_K}: avg_speed_half(40,60 km/h) = 48 km/h"),
    r("PHY-SL-05", "exists", K1, [FQ + " eq1/eq2/eq3/eq_avg", ROUTE],
      "route picks the equation from the givens (u,v,s -> a via eq3; -> t via eq_avg).",
      "configurable", "A qx-qb-template family. Mistakes: u taken as 0, the formula's slipped forms (formulaSlips).",
      "The misconception 'choosing a formula before checking givens' maps to computed slips. An exactly-enough-constraints check is what route does.",
      True, f"{PROBE_K}: route eq3 / eq_avg"),
    r("PHY-SL-06", "exists", K1, [ROUTE],
      "Two cases with the same deceleration (same a@2=a@1) route as eq3 > eq3.",
      "configurable", "A template with a 'linear scaling' mistake (s2 = s1*u2/u1) and a ratio variant.",
      "", True, f"{PROBE_K}: route eq3>eq3"),
    r("PHY-SL-07", "exists", K1, [ROUTE, QBG],
      "Phases chain by continuity (same u@2 = v@1). Probe: eq1 > eq3.",
      "configurable", "A template per phase topology. Mistake: velocity reset to 0 at the phase boundary.",
      "Representation is v_time_graph. A text form tests 'join phases'. If the graph form is required this becomes a new design (graph stimulus).",
      True, f"{PROBE_K}: two-phase route eq1>eq3"),
    r("PHY-SL-08", "small", STATE, [QBC, f"{FIG} vertical_throw"],
      "a = -g throughout and v = 0 at the apex. va_dir computes the apex directions for an oblique projectile but excludes a straight-up throw.",
      "configurable", "A vertical variant in va_dir (concept_choice; small qb-core code). Distractor: 'a = 0 at the top'.",
      "", False, "read qb-core va_dir projectile 'top' phase"),
    r("PHY-SL-09", "small", K1, [FQ + " eq2", "qb templates proj_height (other_root mistake)"],
      "eq2 solved for t returns only the smallest positive root (probe: 1 s, not 3 s). Returning both roots, plus the closed forms u = g(t1+t2)/2 and h = g*t1*t2/2, is a small extension. route's simultaneous solver cannot solve this nonlinear pair.",
      "configurable", "A template whose answer uses both roots; mistakes: ascent time only, sum vs difference of times.",
      "Representation is time_height_graph; same caveat as SL-07 (text form only). 'Do not clone a time-pair template' limits variety.",
      True, f"{PROBE_K}: eq2 t(u=20,a=-10,s=15) -> 1 s only"),
    r("PHY-SL-10", "exists", K1, [FQ + " eq2", ROUTE],
      "Release velocity carried into free fall; eq2 picks the positive root.",
      "configurable", "A template: phase-1 platform motion, then free fall with u = v_release. Mistake: u = 0.",
      "", True, f"{PROBE_M}: balloon at 30 m rising 5 m/s -> t = 3 s"),
    r("PHY-SL-11", "new", K1, [ROUTE],
      "route finds no path for a delayed start with acceleration: the meeting condition x_A(t) = x_B(t - tau) is quadratic and 'simultaneous' only takes linear forms. Needs a two-body, one-time-axis event solver with root selection inside the physical interval.",
      "configurable", "Once a meeting formula or tool exists, a template with these mistakes: delay ignored, wrong time origin, root outside the interval.",
      "Depends on the engine. Validating that the event lies inside the interval is a new check type for the template validator.",
      True, f"{PROBE_K}: 'no route to t@1'"),
    r("PHY-SL-12", "exists", K1, [FQ + " s_nth, eq2"],
      "The confusions include s_n = un + an^2/2 (the rule's misconception). A general interval of length Delta is an eq2 difference in a chain.",
      "configurable", "A template with an interval-length parameter.", "",
      True, f"{PROBE_K}: s_nth(u=2,a=4,n=3) = 12 m"),
    r("PHY-SL-13", "exists", CALC, [MOT],
      "v = dx/dt and a = dv/dt for polynomial x(t) up to degree 3. Degree 4 and non-polynomial x(t) are refused (probe). There is no CAS in the venv (no sympy).",
      "configurable", "A new item model. The qx-qb-template chain cannot call the position tool, so this is a v3-style Python model (polynomial calculus is trivial) or a chain-DSL extension. Operators: x or a reported for v, wrong time, power-rule slip.",
      "Function families limited to cubics give a narrow structural space.",
      True, f"{PROBE_K}: v(2)=-3, a(2)=0; degree-4 and sin refused"),
    r("PHY-SL-14", "small", CALC, [MOT + " poly (parsePoly, deriv, at, roots)"],
      "There is no integration, and the position tool takes x(t), not v(t). Polynomial antiderivative plus splitting at roots of v (roots exist up to quadratic) is small.",
      "configurable", "A v3-style model with a polynomial v(t). Mistake: the signed integral reported as distance.",
      "Representation is v_time_graph; under a strict reading this is a new design (graph stimulus, see SL-18).",
      True, f"{PROBE_M}: QXMath.poly has parsePoly,deriv,at,polyTex,roots only"),
    r("PHY-SL-15", "small", CALC, [MOT + " poly"],
      "Same as SL-14: polynomial integration with initial conditions.",
      "configurable", "A v3-style model. Operators: integration constant omitted, v0 or x0 dropped.",
      "Representation is a_time_graph; strict reading gives new design.", True, f"{PROBE_M}"),
    r("PHY-SL-16", "small", CALC, [MOT + " poly"],
      "a = v dv/dx: polynomial v(x) works with poly deriv and a product. Power-law v = k x^n has a closed form. A general v(x) needs a CAS (none in the repo).",
      "configurable", "A v3-style model. Operators: dv/dx given as a; v^2 used without the 1/2 (energy-style slip); sign/domain errors.",
      "", False, "read math-motion poly helpers; no v(x) tool"),
    r("PHY-SL-17", "exists", GRAPH, [MOT, f"{FIG} motion_plot, xt_tangent"],
      "x(t) -> v(t) computed, and motion_plot renders an x-t curve from a formula with labelled points and hints off (probe).",
      "new design", "A graph-as-stimulus pattern: the figure is bound to instance data, the labelled points carry the answer, and a perceptual-margin check makes sure slopes and extrema are distinguishable by eye without revealing the answer. qb-generic accepts only 3 figure builders (vector_heading, two_vectors, river).",
      "va_dir already uses a figure as the stimulus (projectile path with P), so the pattern has one precedent, but none for graphs.",
      True, f"{PROBE_F}: motion_plot x-t with points rendered; {PROBE_K}"),
    r("PHY-SL-18", "small", GRAPH, [f"{FIG} motion_plot (areas)", MOT],
      "Areas of a piecewise-linear v-t graph with zero crossings: no tool computes them (vt_area is an illustration for constant a). The geometry is trivial.",
      "new design", "A graph stimulus with gridlines/ticks so that the areas are exactly readable; a read-off verification method; the signed-vs-unsigned area operator.",
      "", True, f"{PROBE_F}: piecewise v-t with shaded area rendered"),
    r("PHY-SL-19", "small", GRAPH, [f"{FIG} motion_plot"],
      "Area under a-t plus v0: piecewise-linear integration, as SL-18.",
      "new design", "Graph stimulus as SL-18. Operator: the area reported as the final velocity (v0 forgotten).", "",
      False, "same tools as SL-18; not separately run"),
    r("PHY-SL-20", "new", GRAPH, [f"{FIG} motion_plot"],
      "Needs an admissibility checker on code-defined curves: speed >= 0, x single-valued and continuous in t, finite slope, time not reversing. No such checker exists; it is small but new.",
      "new design", "Options that are graphs (multi-graph figure options), a generator of plausible-but-invalid curves by named violation, and a categorical key.",
      "No item model renders figure options.", False, "read motion_plot params; no checker exists"),
    r("PHY-SL-21", "exists", K1, [FQ + " rel_same, rel_opp, speed", ROUTE],
      "route chains rel_opp > speed for meeting time. The confusions include the sum/difference swap.",
      "configurable", "A template with several starting offsets. Mistake: speeds subtracted when they should be added, or the reverse.",
      "", True, f"{PROBE_V}: route rel_opp>speed"),
    r("PHY-SL-22", "small", CALC, [MOT + " poly roots"],
      "Critical points of polynomial motion functions (roots up to quadratic) exist. Classifying max/min and comparing with interval endpoints is a little new code.",
      "configurable", "A v3-style model. Operators: first stationary point taken as the maximum, endpoint ignored, minimum reported.",
      "L5 'insight' is not produced by this; items will likely land at L3-L4. Physical scenarios (for example closest approach of two bodies) need authoring. Representation equation_and_graph: strict reading gives new design.",
      False, "read math-motion roots/turn logic; turn ran in " + PROBE_K),

    # ------------------------------------------------------------------ Motion in a Plane
    r("PHY-MP-01", "small", FACT, [],
      "Curated scalar/vector table (current, pressure and finite angular displacement are the traps). kb.Q has no vector flag.",
      "configurable", "A selection item model (dim_equiv pattern) on the table. Distractor: 'has a direction, so it is a vector'.",
      "MP COVERAGE planned QTY-CLASS (authored); it was not built. L1 recall.", False, "read kb.Q fields; MP COVERAGE row 1"),
    r("PHY-MP-02", "exists", VEC, [QBG, FF + " comp_x/comp_y", REF],
      "", "exists", "", "vec_comp v2 (find_x/find_y). Operators: swap, sign, swap_sign, whole. vector_heading figure. Numeric-entry with 4 computed wrong answers.",
      True, MP_RUN),
    r("PHY-MP-03", "exists", VEC, [QBG, FF + " resultant", REF],
      "Truth by correct_if between |A-B| and A+B.",
      "exists", "", "vec_resultant possible_R: multi-correct 'which sizes are possible', with rule-checked options. Single-correct form and component-vs-magnitude feasibility (a component exceeding the magnitude) would be configuration.",
      True, MP_RUN),
    r("PHY-MP-04", "exists", VEC, [QBG, FF + " resultant, resultant_perp", REF],
      "", "exists", "", "vec_resultant find_R. Operators add, diff, leg ('adding magnitudes'). two_vectors figure.",
      True, MP_RUN),
    r("PHY-MP-05", "small", VEC, [FF + " comp_x/comp_y", QBG],
      "Rotated-axis components = comp_x/comp_y of (theta - phi). Those formulas are dimension-typed (velocity only): the probe failed for a displacement vector. Chains take cosine only through typed formulas or hand-supplied sin/cos data, so a dimension-generic rotation is a small new piece.",
      "configurable", "A template with a tuple answer and these operators: active rotation used for passive, angle sign, sin/cos swap.",
      "The active/passive convention must be stated without stating the transformation. Tuple answers need v3's majority-answer cue check, which the JS machinery lacks.",
      True, f"{PROBE_V}: comp_x refused 'm' (wants velocity)"),
    r("PHY-MP-06", "small", VEC, [FF + " height_distance (atan)", "pythagoras"],
      "Magnitude works for lengths. The angle comes from tan^-1 without quadrant handling: (-3, 4) gives -53.13 deg, not 126.87 deg (probe). Needs an atan2 helper.",
      "configurable", "A template whose operators are the rule's misconception: wrong quadrant, ratio inverted, sign dropped.",
      "", True, f"{PROBE_V}: angle(-3,4) = -53.13 deg"),
    r("PHY-MP-07", "small", VEC, [FF + " work_angle", f"{FIG} dot_product, cross_product"],
      "Magnitude-angle dot product exists only as W = F s cos(theta), typed to force and displacement. Component-form dot products and z-cross products fit the 'sum' formula shape but are not declared.",
      "configurable", "A template. Operators: sin for cos, a vector reported for a scalar, sign for obtuse angles, wrong order in the cross product.",
      "Options of different types (scalar vs vector) trigger the unique-form cue (verify.py G2) unless all options share a form.",
      True, f"{PROBE_V}: work_angle(10 N, 5 m, 120 deg) = -25 J"),
    r("PHY-MP-08", "exists", K2, [QBG, FF + " pythagoras", FQ + " avg_speed", REF],
      "Leg components (product with sin/cos data) + sum + pythagoras (length) + divide by time: all chain-expressible, as xy_const displacement does.",
      "configurable", "A DISP-2D template (deferred in MP COVERAGE). Mistake: average speed reported as average velocity, and the reverse; unit conversion.",
      "The map diagram is illustrative.", False, "xy_const pools verified (" + "build_pool --check, reference.py" + "); DISP-2D not built"),
    r("PHY-MP-09", "exists", VEC, [QBG, FF + " river_resultant"],
      "Component subtraction via sum and the magnitude via river_resultant (velocity-typed, which fits).",
      "configurable", "New rel_vel contexts (car-to-car, aircraft and wind). Mistakes: velocities added instead of subtracted, frame reversed.",
      "The direction angle inherits MP-06's quadrant gap. Note: MP COVERAGE reports 2-D relative velocity removed from the rationalised NCERT chapter (a syllabus question, not a design one).",
      False, "rel_vel pools verified; general-observer variant not built"),
    r("PHY-MP-10", "exists", VEC, [QBG, FF + " river_*", REF, f"{FIG}/qb-core river figure"],
      "", "exists", "", "rel_vel v2: cross_drift, opposite, can_cross (impossible case). Operators res, width, straight ('ground velocity ignored'). Some variants have only 2 computed wrong answers, enough for numeric entry, not for a 4-option MCQ.",
      True, MP_RUN),
    r("PHY-MP-11", "small", VEC, [FF + " river_upstream (asin), height_distance (atan, length-typed)"],
      "The rain-umbrella angle needs tan^-1(v_rel_x / v_rel_y) for velocities. The only atan formula is length-typed, and there is no quadrant handling.",
      "configurable", "A rel_vel-style template (umbrella or flag angle). Operators: angle from the wrong axis (complement), velocities added.",
      "Planned in MP COVERAGE (REL-VEL) but not built.", False, "read formula typing; see MP-06 probe"),
    r("PHY-MP-12", "new", PURSUIT, [],
      "Closed form for symmetric n-gon pursuit (t = d / (v(1 - cos(2*pi/n)))). An independent check needs an ODE simulation. Nothing exists.",
      "hard", "An insight archetype; novelty beyond the classic polygon setups.",
      "L5 single-insight item with a tiny structural space (n, side, speed). The originality constraint ('avoid familiar reproduced setups') cannot really be met by any generator, because every instance is the classic problem with new numbers. The straight-path distractor d/v is computable, but the item value is in the insight.",
      False, "grep: no pursuit or ODE code"),
    r("PHY-MP-13", "exists", K2, [QBG, REF],
      "", "exists", "", "proj_level v3 / proj_height. Operators unresolved and full_u ('launch speed as horizontal component'). No figure on proj_level.",
      True, MP_RUN),
    r("PHY-MP-14", "exists", K2, [QBG, FQ + " eq2", REF],
      "", "exists", "", "proj_level find_T and proj_height find_T. Operators other_root, level and top_only cover 'retaining t = 0' and the wrong root.",
      True, MP_RUN),
    r("PHY-MP-15", "exists", K2, [FQ + " eq3", FF + " proj_height"],
      "eq3 with v = 0 gives H (probe).",
      "configurable", "A find_H variant. Mistake: total velocity set to 0 at the apex, giving u^2/2g. The apex-speed check reuses va_dir's top phase.",
      "No family asks for H numerically; proj_compare only compares heights.", True, f"{PROBE_M}: H = 360/49 m"),
    r("PHY-MP-16", "exists", K2, [QBG, REF],
      "", "exists", "", "proj_height find_R. The 'level' operator is the rule's misconception (equal-height range formula used). Only 2 computed wrong answers: numeric entry yes, 4-option MCQ no.",
      True, MP_RUN),
    r("PHY-MP-17", "exists", K2, [QBG, REF],
      "Closed forms on sampled complementary pairs.",
      "exists", "", "proj_compare: computed statements about time, height, range and speed at the top. 'Assuming all properties equal' is a live option. Multi-select format.",
      True, MP_RUN),
    r("PHY-MP-18", "small", K2, [ROUTE + " simultaneous", "qb templates proj_constrained (two_angles)"],
      "Two observed points give equations linear in p = tan(theta) and q = g/(2u^2 cos^2(theta)), so the existing linear 'simultaneous' tool applies once a trajectory formula (y = x tan(theta) - g x^2/(2u^2 cos^2(theta))) is declared. Root ambiguity is handled as in proj_constrained.",
      "new design", "Construction of observation sets with a proof of uniqueness (or explicit two-solution answers); an answer type with several valid solutions; distractors from the discarded root.",
      "proj_constrained two_angles/possible is a partial precedent. L5 'multi-observation' depth is unproven.",
      False, "read proj_constrained and route.simultaneous; trajectory formula absent from the FORMULAS list"),
    r("PHY-MP-19", "exists", K2, [QBG, FF + " pythagoras"],
      "Positions at two times (as in xy_const position), displacement magnitude, then divide by the interval.",
      "configurable", "A template. Operator: mean of the endpoint speeds. 'Path length / time' is not chain-computable (arc length), so that distractor needs new code or is omitted.",
      "", False, "xy_const verified; variant not built"),
    r("PHY-MP-20", "exists", K2, [QBG],
      "|dp| = m g dt via a product chain (probe). Speeds at two times via eq1 per axis and river_resultant for the 'change in speed' distractor.",
      "configurable", "A template with a magnitude + direction answer. The direction is a choice part. Operator: m*(change in speed), which is 0 for a full level flight (a strong distractor).",
      "", True, f"{PROBE_M}: dp = 6 kg m/s"),
    r("PHY-MP-21", "exists", K2, [QBG, FF + " river_resultant"],
      "For a projectile: v from its components (river_resultant), a_n = g*v_x/v and R = v^2/a_n are product chains. General differentiable trajectories (the rule's construction) would need calculus beyond what exists.",
      "configurable", "A template (projectile only). Operator: v^2/g (total acceleration used as normal).",
      "L5 target, but the chain makes it a 3-4 step L3-L4 item; the depth claim is unsupported.", False, "chain feasibility reasoned from typed formulas; not run"),
    r("PHY-MP-22", "small", VEC, [FF + " comp_x/comp_y, river_resultant", f"{FIG} circular_motion"],
      "|dv| is chain-computable from velocity components (velocity-typed formulas fit). The direction of dv, which is the rule's focus, needs atan2 or a direction classifier (MP-06 gap). No |dv| = 2v sin(dtheta/2) formula is declared (probe).",
      "configurable", "A template, plus a va_dir-style direction choice. Operators: dv = 0 ('constant speed means constant velocity'), arc length v*dtheta, 2v.",
      "", True, f"{PROBE_M}: no chord/dv formula"),
    r("PHY-MP-23", "exists", CIRC, [QBG, REF],
      "", "exists", "", "ucm_num v2 (find_a, find_a_rpm, spot_error) with operators diameter, no_square, no_2pi and no_60. The direction misconception ('acceleration tangent') is covered by va_dir ucm. find_a has only 2 computed wrong answers.",
      True, MP_RUN),
    r("PHY-MP-24", "small", CIRC, [FF + " pythagoras (length-typed), resultant_perp (force-typed)"],
      "There is no formula for the magnitude of an acceleration vector: pythagoras rejects m/s^2 and resultant_perp wants forces (probe). Needs a dimension-generic magnitude or an acceleration-typed declaration. a_t from v(t) needs the poly derivative.",
      "configurable", "A template. Operators: radial only, tangential only, magnitudes added.", "",
      True, f"{PROBE_V}: pythagoras/resultant_perp refuse m/s^2"),
    r("PHY-MP-25", "exists", CIRC, [QBG, FQ + " period"],
      "omega = 2*pi*n/60 as a product chain, and T = 1/nu (probe). ucm_num already chains rpm.",
      "configurable", "New ucm_num variants asking for omega, T, f or the angle swept. Operator: 2*pi forgotten (no_2pi exists).",
      "", True, f"{PROBE_M}: omega(90 rpm) = 9.4248 rad/s; T(5 Hz) = 0.2 s"),
    r("PHY-MP-26", "not computable", PROP, [SB + " assertion_reason format (LLM verdicts)"],
      "The truth of general physical propositions and especially 'R explains A' is judgement. Some individual propositions can be checked by computation or counterexample, but not the explanatory link.",
      "hard", "A verified proposition bank with expert-approved truth and explanation links; a leak-safe A-R generator.",
      "solve-build derives the option from LLM-written verdicts, which does not make them correct. v3 measured that LLM judges miss real leaks, and the critic re-measurement is pending (exp2). No reliable automated design is known; per-item human review is needed.",
      False, "read solve-build.js theory kinds (lines ~1085-1260)"),
]

assert [e["rule_id"] for e in ENTRIES] == [x["rule_id"] for x in RULES], "rule order/ids differ from the rulebook"

# Rules whose design score depends on whether the rule's graph representation is mandatory
STRICT_GRAPH = {"PHY-SL-07", "PHY-SL-09", "PHY-SL-14", "PHY-SL-15", "PHY-SL-22"}

UNSURE = [
    ("PHY-UM-05", "Scored design 'configurable' although v3 evaluated sigfig under this rule. The model tests precision-in-arithmetic, not zero counting, and lacks the rule's misconception. If 'covers the topic' is enough, it is 'exists'."),
    ("PHY-UM-06, PHY-UM-12", "Construct conflict: the rule asks to state the convention, and stating it reveals the tested knowledge. 'Configurable' assumes the convention is tested without being named. If the rule text is binding, the design is 'hard' (reading comprehension only)."),
    ("PHY-UM-07, PHY-UM-08", "Engine 'new' although the code is tiny. The score reflects that nothing exists to extend, not the effort. The design depends on stating a criterion that does not give the answer away."),
    ("PHY-UM-17", "Engine 'exists', but a singular basis is reported as 'inconsistent' or 'underdetermined', not as rank-deficient. Items explaining why a basis is invalid need that fixed."),
    ("PHY-UM-19", "Scored as a computable 'cannot be ruled out' variant plus new design. The rule asks for assertion-reason; in that form it is 'not computable / hard' like MP-26."),
    ("PHY-SL-07, SL-09, SL-14, SL-15, SL-22", "Design 'configurable' only for a text or equation form. Their representations are graphs (v_time, time_height, a_time, equation_and_graph). Under a strict reading all five are 'new design' (see the strict totals)."),
    ("PHY-SL-11", "'new' vs 'small' engine: a two-body meeting formula with delay could be hand-declared as one FORMULAS entry with a custom root selector. I scored 'new' because route and simultaneous cannot express it and event checks inside intervals do not exist."),
    ("PHY-SL-22, PHY-MP-18, PHY-MP-21", "Computable and designable as numerics, but the L5 depth the rules target is unlikely to emerge from chained formulas. The difficulty claims are unsupported."),
    ("PHY-MP-12", "'hard' rather than 'new design': the item is buildable, but it fails the originality constraint by nature."),
    ("PHY-MP-08, MP-19, MP-21", "Engine 'exists' by reasoning about chain composition (typed formulas, product/sum). Not run as templates."),
    ("All 'exists' design scores from MP families (MP-02, 03, 04, 10, 13, 14, 16, 17, 23)", "These are guided numeric-entry or multi-select items, status in_review, and the owner review found repetition and layout leaks. Several variants have only 1-2 computed wrong answers, enough for numeric entry but not for a 4-option single-correct MCQ. The MP stems have no v3-style must_not_state contract; leak control is by review."),
    ("All 'exists' design scores from v3 (UM-02, 03, 09, 10, 11, 13, 14, 15, 16, 18)", "The usability figures come from a single non-blind reviewer (the author). UM-10 and UM-16 lack the rule's named misconception as an operator. UM-03 uses hypothetical, not real, unit systems."),
]

GAPS = [
    ("No Motion in a Straight Line item model or template exists", "All 22 SL rules have design score 'configurable' or worse; none 'exists'. The kinematics engines (route, position) have never been used by a generator."),
    ("Two machineries that do not meet", "The kinematics and vector engines are JavaScript (math-*.js, qb-generic chains). The MCQ assembly with anti-cue selection (choose_distractors, rank balancing), the must_state/must_not_state leak contract and the generic cue checks are Python (v3). Every 'configurable' SL/MP rule that must be a single-correct MCQ needs a port in one direction or the other, or a bridge. The qx-qb-template chain also cannot call the position tool, which blocks the calculus rules from the JSON route."),
    ("Graph and figure as stimulus", "SL-17, 18, 19, 20 need it outright; SL-07, 09, 14, 15 and 22 need it under a strict reading; UM-08 needs it with an instrument figure. figures-phys.js renders the curves (verified), but no item model binds a figure to instance data with a readability and no-answer-reveal check. qb-generic accepts 3 figure builders."),
    ("Verified propositions, statements and categorical judgements", "MP-26 (hard), UM-19, SL-02 (statement truth on a computed motion), UM-07 and UM-08 (categorical verdict from data and a stated criterion), SL-20 (graph options). The only statement machinery (solve-build theory kinds) takes LLM-written verdicts."),
    ("Dimension-typed formulas instead of a vector engine", "comp_x/comp_y accept only velocities, pythagoras only lengths, resultant_perp only forces, and atan has no quadrant handling (all verified by running). MP-05, 06, 07, 11, 22 and 24 each hit this. A small dimension-generic vector module would clear most of them. The earlier 'vector algebra engine' is an aspiration, not a component."),
    ("Calculus limited to polynomial x(t) of degree 3 or less, with no integration and no CAS", "SL-14, 15, 16 and 22 and general MP-21 trajectories. Polynomial integration is easy; anything else needs sympy or similar (not installed)."),
    ("Rule text in conflict with a leak-free design", "UM-06 and UM-12 ask to state the convention that is being tested."),
    ("L5 insight items", "MP-12 (hard), MP-18, SL-22 and MP-21 are computable, but no archetype produces the insight the level claims."),
]


def table_row(e):
    d = e["design"]
    m = d["missing"] or "-"
    return f"| {e['rule_id']} | {e['engine']['score']} | {e['engine']['family']} | {d['score']} | {m} | {'yes' if e['verified_by_running'] else 'no'} |"


def main():
    (HERE / "coverage_68.json").write_text(json.dumps({"rules": ENTRIES}, indent=1, ensure_ascii=False))
    eng = Counter(e["engine"]["score"] for e in ENTRIES)
    des = Counter(e["design"]["score"] for e in ENTRIES)
    strict = Counter("new design" if e["rule_id"] in STRICT_GRAPH else e["design"]["score"] for e in ENTRIES)
    fam = Counter(e["engine"]["family"] for e in ENTRIES)
    by_ch = {}
    for e in ENTRIES:
        ch = e["rule_id"].split("-")[1]
        by_ch.setdefault(ch, {"engine": Counter(), "design": Counter()})
        by_ch[ch]["engine"][e["engine"]["score"]] += 1
        by_ch[ch]["design"][e["design"]["score"]] += 1
    ran = sum(e["verified_by_running"] for e in ENTRIES)
    ES = ["exists", "small", "new", "not computable"]
    DS = ["exists", "configurable", "new design", "hard"]
    fam_rules = {}
    for e in ENTRIES:
        fam_rules.setdefault(e["engine"]["family"], []).append(e["rule_id"].replace("PHY-", ""))
    fam_scores = {f: Counter(e["engine"]["score"] for e in ENTRIES if e["engine"]["family"] == f) for f in fam}

    L = []
    L.append("# Coverage audit: 68 Physics rules, engine vs question design (2026-10-13)\n")
    L.append("Independent reviewer, read-only on the repository except `experiments/qb_rules/v4/coverage_audit/`. "
             "This audit tests the 'about seven engines' estimate in `ARCHITECTURE_ASSESSMENT_2026-10-13.md` section 2. "
             "Data: `coverage_68.json` (written by `build.py`); probes: `scratch/`. No LLM calls, no stored question text read.\n")
    L.append("## Scales\n")
    L.append("- **Engine**: `exists` = a component computes the key and the computable wrong answers today; `small` = a small extension of an existing component "
             "(new formula declarations, a missing root, KB entries, a helper); `new` = no component to extend; `not computable` = correctness rests on judgement.")
    L.append("- **Design**: `exists` = a working item model (v3 model or MP template family) already covers the micro-skill; `configurable` = an existing archetype "
             "(v3 numeric/tuple/selection MCQ with error operators, qx-qb-template chain with mistakes, va_dir concept choice) plus new data, setups and operators. "
             "This includes writing a new v3-style Python model in an existing archetype, which is code, not data; the note says which route. "
             "`new design` = needs a new archetype, representation, answer type or verification method; `hard` = no reliable automated design known.")
    L.append("- Representation rule: a situation diagram that only depicts what the text states is treated as optional. A graph whose reading is the skill, or "
             "that carries the data, is essential. Five rules whose representation is a graph but whose skill survives in equation form are scored leniently, "
             "and the strict alternative is reported.\n")
    L.append("## Totals\n")
    L.append("| Axis | " + " | ".join(ES) + " |")
    L.append("|---|" + "---|" * len(ES))
    L.append("| Engine (68) | " + " | ".join(str(eng[s]) for s in ES) + " |")
    L.append("\n| Axis | " + " | ".join(DS) + " |")
    L.append("|---|" + "---|" * len(DS))
    L.append("| Design (68), lenient on graph representation | " + " | ".join(str(des[s]) for s in DS) + " |")
    L.append("| Design (68), strict: graph representation required | " + " | ".join(str(strict[s]) for s in DS) + " |")
    L.append("\nBy chapter:\n")
    L.append("| Chapter | Engine " + "/".join(ES) + " | Design " + "/".join(DS) + " |")
    L.append("|---|---|---|")
    for ch, name in [("UM", "Units and Measurements (20)"), ("SL", "Motion in a Straight Line (22)"), ("MP", "Motion in a Plane (26)")]:
        L.append(f"| {name} | " + " / ".join(str(by_ch[ch]['engine'][s]) for s in ES) + " | " + " / ".join(str(by_ch[ch]['design'][s]) for s in DS) + " |")
    L.append(f"\nVerified by running code: {ran}/68 rules (the rest by reading code; marked per rule).\n")
    L.append("**Both axes good** (engine exists and design exists): " + str(sum(1 for e in ENTRIES if e['engine']['score'] == 'exists' and e['design']['score'] == 'exists'))
             + " rules. **Engine computable today but no item model** (engine exists, design not exists): "
             + str(sum(1 for e in ENTRIES if e['engine']['score'] == 'exists' and e['design']['score'] != 'exists')) + " rules.\n")
    L.append("## Engine families (my grouping)\n")
    L.append("| Family | Rules | Count | exists / small / new / not computable |")
    L.append("|---|---|---|---|")
    for f, n in fam.most_common():
        c = fam_scores[f]
        L.append(f"| {f} | {', '.join(fam_rules[f])} | {n} | {c['exists']} / {c['small']} / {c['new']} / {c['not computable']} |")
    L.append("\n**Against the earlier estimate (seven engines plus propositions plus bespoke).** The grouping into families broadly holds: I count 15 families, several of them tiny. "
             "What does not hold is the claim that these are engines in the sense of reusable components:")
    L.append("- dimension algebra is one real engine (kb.py);")
    L.append("- kinematics is a declared-formula library with a route-finder, typed per physical dimension;")
    L.append("- vector algebra is a handful of dimension-typed formulas, with no quadrant-aware angle;")
    L.append("- calculus covers cubic polynomials, with no integration;")
    L.append("- measurement numerics is one function set per v3 model, not a shared engine.")
    L.append("\nDifferences in assignment:")
    L.append("- SL-02, SL-03 and SL-08 are computable from a kinematic state, not propositions.")
    L.append("- UM-01 and MP-01 are fact tables (deterministic once curated), not propositions.")
    L.append("- Only MP-26 is genuinely not computable.")
    L.append("- UM-07 and UM-08 need small data-model engines that do not exist.")
    L.append("\n## Most common design gaps\n")
    for i, (g, why) in enumerate(GAPS, 1):
        L.append(f"{i}. **{g}.** {why}")
    L.append("\n## Per-rule table\n")
    L.append("| Rule | Engine | Engine family | Design | Missing for design | Ran |")
    L.append("|---|---|---|---|---|---|")
    for e in ENTRIES:
        L.append(table_row(e))
    L.append("\nPer-rule notes, components and evidence are in `coverage_68.json`.\n")
    L.append("## Where I am unsure\n")
    for k, why in UNSURE:
        L.append(f"- **{k}**: {why}")
    L.append("\n## What was run (scratch/)\n")
    L.append("- `v3/test_models.py` (offline; all tests ok) and `v3/kb.py` (relations validate). These cover the 11 v3-evaluated rules.")
    L.append("- `node experiments/qb/build_pool.js --check` (pools byte-identical) and `python3 experiments/qb/reference.py` (every MP instance and hand case agrees).")
    L.append("- `scratch/mp_instances.js`: one instance per MP variant (stem, key, computed wrong answers, choice parts).")
    L.append("- `scratch/list_formulas.js`: the 98 declared formulas.")
    L.append("- `scratch/probe_kinematics.js`: position-tool derivatives and distance; degree-4 and non-polynomial refusals; route for SL-05, 06 and 07; s_nth; eq2's single root; the failed delayed-meeting route.")
    L.append("- `scratch/probe_vectors.js`: dimension typing of comp_x, pythagoras and resultant_perp; atan without quadrant; work_angle; relative-motion route.")
    L.append("- `scratch/probe_misc.js`: release from a balloon; QXMath.poly contents; H via eq3; product chains for dp and omega; no |dv| formula.")
    L.append("- `scratch/probe_units.js`: deg->rad works; arcsec, AU, ly, dyn and erg are not parsed.")
    L.append("- `scratch/probe_kb.py`: alternate bases and singular-basis reporting; missing cross-domain quantities; base-quantity classification by dimensions fails; rounding conventions.")
    L.append("- `scratch/probe_figures.js`: motion_plot x-t with labelled points, piecewise v-t with areas, vector_diagram, vernier with zero error, target_shots.")
    L.append("\n## Component legend\n")
    L.append("v3 = `experiments/qb_rules/v3/`; qb-generic.js, qb-core.js, math-*.js, solve-*.js and figures-phys.js are in `frontend/notes/`; templates are in `frontend/notes/data/qb/templates/`.")
    (HERE / "coverage_68.md").write_text("\n".join(L) + "\n")
    print("engine", dict(eng)); print("design", dict(des)); print("design strict", dict(strict)); print("families", dict(fam)); print("ran", ran)


if __name__ == "__main__":
    main()
