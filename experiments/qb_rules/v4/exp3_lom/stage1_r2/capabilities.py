"""Question-construction capabilities and the skill-to-capability coverage map (Stage 1 revision r2).

Status vocabulary (used everywhere in r2; no other word is used for "reuse"):
  IQ  implemented AND already used to produce evaluated questions (v3 UM item models, MP template families)
  IN  implemented and checked by a probe, but never used by a question generator (JS formulas, figure tools,
      solve-build theory kinds): reusable in principle, unproven for question design
  EX  needs a small extension of existing code
  NEW needs new work
  DEF deliberately deferred (reason given)
A capability counts as REUSABLE only after Stage 2 shows it producing usable items in a second chapter without
changing its code (the transfer test in STAGE2_PLAN.md). Until then every K below is a prediction.
"""

CAPS = {
    "K1": {"name": "Numeric MCQ assembly with computed distractors and cue control",
           "status": "IQ", "evidence": "v3/common.py (choose_distractors, rank balancing), v3/verify.py generic checks; 42 UM items evaluated",
           "general": "any numeric question in any subject", "transfer_test": "already used in UM; Stage 2 uses it unchanged for LoM"},
    "K2": {"name": "Quantity-generic vector and force-balance solver (components, net force, equilibrium, springs)",
           "status": "NEW", "evidence": "JS vector formulas are tied to one quantity each and have no quadrant-aware angle tool (coverage audit probes); free_body adds vectors but checks no physics (FM5)",
           "general": "Motion in a Plane (vectors), statics, electrostatics (charged bob)", "transfer_test": "Motion in a Plane: vector components and resultant (PHY-MP-02, 04) without code change"},
    "K3": {"name": "Friction decision engine (moves or not; static value; kinetic acceleration; direction)",
           "status": "NEW", "evidence": "friction_ramp returns limits but decides nothing; pulley_blocks decides only two cases (Stage 1 probes)",
           "general": "Work-Energy (friction work), rotation (rolling threshold)", "transfer_test": "none available yet in the three built chapters; checked across LoM skills only (stated limitation)"},
    "K4": {"name": "Connected-body solver (strings, pulleys, contact; constraints between accelerations)",
           "status": "EX", "evidence": "two-equation solver handles two bodies only; no constraint builder (Stage 1 probes)",
           "general": "rotation (pulley with inertia), systems of particles", "transfer_test": "deferred with its skills"},
    "K5": {"name": "Momentum bookkeeping (conservation along axes, relative velocities, mass flow)",
           "status": "EX", "evidence": "momentum and impulse formulas exist (IN); no relative-velocity or mass-flow relation",
           "general": "systems of particles, collisions", "transfer_test": "planned for Stage 3"},
    "K6": {"name": "Circular-dynamics and accelerating-frame relations (centripetal from real forces; pseudo-force)",
           "status": "EX", "evidence": "centripetal and banking formulas exist (IN); conical pendulum, vertical circle and pseudo-force relations missing",
           "general": "rotation, gravitation", "transfer_test": "planned for Stage 3"},
    "K7": {"name": "Statement bank with stored truth, explanation links and conditions; assembly into statement sets, assertion-reason and classification items",
           "status": "NEW", "evidence": "solve-build theory kinds compute a key from verdicts but trust the verdicts and accept malformed records (FM2)",
           "general": "every chapter and subject", "transfer_test": "Units and Measurements conceptual rules (PHY-UM-01, UM-19) and Motion in a Straight Line (PHY-SL-02, 03)"},
    "K8": {"name": "Free-body-diagram items: interaction model -> valid force set; diagram error operators; physical-validity checker; code-drawn figures with neutral labels",
           "status": "NEW", "evidence": "free_body draws any arrows and accepts physically invalid diagrams (FM5); default labels leak formulas (FM3)",
           "general": "every force chapter", "transfer_test": "Motion in a Plane: forces on a projectile at the top and on a body in uniform circular motion (PHY-MP-15, MP-23)"},
    "K9": {"name": "Graph-stimulus items: piecewise-linear graphs generated from the problem, read slope/area/intercept, leak-safe rendering",
           "status": "NEW", "evidence": "figure tools render graphs (IN) but no item binds a graph to its data with readability and leak checks (coverage audit)",
           "general": "Motion in a Straight Line (x-t, v-t, a-t), Work-Energy (F-x), thermodynamics (P-V)", "transfer_test": "Motion in a Straight Line v-t and a-t areas (PHY-SL-18, 19)"},
    "K10": {"name": "Comparison and scaling items (what happens to X if Y doubles; rank cases)",
            "status": "NEW", "evidence": "no comparison pattern exists in v3; MP has one compare family (PROJ-COMPARE) built as a template",
            "general": "every quantitative chapter", "transfer_test": "planned for Stage 3"},
    "K11": {"name": "Decision items (which case applies: moves or not, slack or taut, contact or not) with the decision computed by an engine",
            "status": "NEW", "evidence": "none", "general": "mechanics generally", "transfer_test": "planned for Stage 3"},
}

ENGINE_STATUS = {"full": "IN", "partial": "EX", "none": "NEW"}   # Stage 1 agent's engine scores, re-labelled

# skill -> capabilities needed, planned stage, reason. Stage 2 is chosen to TEST reuse (two numeric engines, the
# statement bank, free-body diagrams and graphs), not to maximise coverage.
SKILL_PLAN = {
    "LOM-01": (["K7"], "Stage 2", "conceptual pattern (statement bank)"),
    "LOM-02": (["K2", "K10", "K1"], "Stage 3", "needs the comparison pattern"),
    "LOM-03": (["K2", "K1"], "Stage 2", "core numeric use of the force-balance engine"),
    "LOM-04": (["K2", "K5", "K1"], "Stage 3", "vector momentum change; follows K2"),
    "LOM-05": (["K5", "K1", "K7"], "Stage 3", "impulse; qualitative part via K7"),
    "LOM-06": (["K9", "K1"], "Stage 2", "graph pattern (area)"),
    "LOM-07": (["K9", "K1"], "Stage 2", "graph pattern (slope)"),
    "LOM-08": (["K5", "K1"], "Owner decision", "variable mass is outside the NEET wording (JEE Advanced); keep or drop"),
    "LOM-09": (["K7", "K8"], "Stage 2", "conceptual and diagram patterns"),
    "LOM-10": (["K4", "K1"], "Stage 3", "connected bodies; follows K4"),
    "LOM-11": (["K5", "K1"], "Stage 3", "momentum bookkeeping"),
    "LOM-12": (["K5", "K1"], "Stage 3", "momentum bookkeeping with relative velocity"),
    "LOM-13": (["K7", "K4"], "Stage 2", "conceptual part via K7; numeric part in Stage 3"),
    "LOM-14": (["K8"], "Stage 2", "free-body-diagram pattern"),
    "LOM-15": (["K2", "K1"], "Stage 2", "equilibrium via K2"),
    "LOM-16": (["K2", "K1"], "Stage 2", "resultant and equilibrant via K2"),
    "LOM-17": (["K3", "K11", "K1"], "Stage 2", "friction decision engine"),
    "LOM-18": (["K2", "K3", "K1"], "Stage 2", "normal force from the perpendicular balance"),
    "LOM-19": (["K2", "K3", "K1"], "Stage 3", "optimisation (best angle); assigned (was unassigned in Stage 1)"),
    "LOM-20": (["K3", "K1"], "Stage 2", "friction decision engine"),
    "LOM-21": (["K3", "K11", "K1"], "Stage 2", "friction on an incline"),
    "LOM-22": (["K3", "K7", "K1"], "Stage 2", "friction direction (decision) and limit"),
    "LOM-23": (["K7"], "Stage 2", "conceptual pattern"),
    "LOM-24": (["K3", "K4", "K11", "K1"], "Stage 3", "needs K3 and K4 together"),
    "LOM-25": (["K4", "K1"], "Stage 3", "connected bodies"),
    "LOM-26": (["K4", "K3", "K11", "K1"], "Stage 3", "connected bodies with a friction decision"),
    "LOM-27": (["K4"], "Deferred", "JEE Advanced constraint problems; needs a constraint builder; low NEET value"),
    "LOM-28": (["K4"], "Deferred", "massive rope (continuous mass); JEE level; low NEET value"),
    "LOM-29": (["K2", "K1"], "Stage 2", "spring force and balance readings via K2; assigned (was unassigned in Stage 1)"),
    "LOM-30": (["K4", "K2"], "Deferred", "instantaneous accelerations after a cut; JEE Advanced"),
    "LOM-31": (["K2", "K1"], "Stage 2", "normal force in an accelerating lift via K2"),
    "LOM-32": (["K6", "K2", "K1"], "Owner decision", "pseudo-forces: JEE Advanced syllabus, not NEET/CBSE wording; keep or drop"),
    "LOM-33": (["K7", "K8"], "Stage 2", "conceptual and diagram patterns"),
    "LOM-34": (["K6", "K1"], "Stage 3", "circular dynamics relations"),
    "LOM-35": (["K6", "K3", "K1"], "Stage 3", "circular dynamics with friction"),
    "LOM-36": (["K6", "K2", "K1"], "Stage 3", "banking"),
    "LOM-37": (["K6", "K2", "K1"], "Owner decision", "conical pendulum: not named in any syllabus line; standard in JEE coaching"),
    "LOM-38": (["K6", "K1"], "Owner decision", "vertical circle: NEET lists it under Work, Energy and Power; hump/dip is Laws of Motion"),
}
