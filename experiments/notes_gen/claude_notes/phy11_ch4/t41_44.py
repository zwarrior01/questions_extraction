from build import *

# ============================================================== 4.1 Introduction
need = [
    P("in-p1", r"Chapters 2 and 3 described motion: uniform motion needs only velocity, non-uniform motion needs acceleration too. They "
               r"never asked **why** a body moves the way it does. This chapter answers that question with three laws found by Newton, built on Galileo's ideas.", c=["question"]),
    L("in-l1", [
        "**To start motion** you need a push or pull: kick a football, throw a stone up; a breeze swings branches; a flowing river carries a boat along without rowing.",
        "**To stop motion** you also need one: you stop a rolling ball by pushing against its motion.",
        "**The push can be at a distance**: gravity pulls a falling stone; a magnet pulls a nail without touching it.",
    ], title="What everyday experience tells us", quick="Starting, stopping or turning a motion needs an external force, by contact or at a distance.",
       c=["force-needed"]),
    D("in-d1", "Force", r"A push or a pull by an **external agency** that can change a body's state of motion. It may act by "
      r"**contact** (hand, wind, a stream) or **at a distance** (gravity, magnetism).",
      quick="Force: an external push or pull; by contact or at a distance.", c=["force-needed"]),
    P("in-p2", r"So far so good. The real question is subtler: if a body is already **moving uniformly** (a skater gliding straight on "
               r"smooth ice at constant speed), is a force needed **to keep it moving**? The answer took two thousand years.",
      c=["question"]),
    CHK("in-chk", [
        ("Which of these shows a force acting without contact?", ["a footballer kicking a ball", "wind bending a branch",
          "a magnet pulling an iron nail", "a hand stopping a rolling ball"], 2, "Magnetic (and gravitational) forces act at a distance."),
        ("An external force is needed to:", ["keep any moving body moving", "start, stop or change a body's motion",
          "keep a body at rest", "keep a body's mass constant"], 1, "Force changes the state of motion; whether it is needed to keep motion going is the subject of 4.2–4.4."),
    ]),
]

concepts_41 = {
    "force-needed": con("in-d1", "Force", "External push or pull that changes motion; by contact or at a distance."),
    "question": con("in-p2", "The key question", "Is a force needed to keep a body in uniform motion?"),
}

NOTE_41 = note("4.1", "9fdb538e-239d-4064-89b0-d66f5030fa29", "Introduction", [
    sub("need-for-force", "57990fca-7ce2-42cf-b247-82717afb4c2c", "The need for an external force to change motion", need),
], concepts_41, [
    "Chapters 2–3 described motion; this chapter explains what governs it.",
    "Starting or stopping a motion needs an external force.",
    "A force may act by contact or at a distance (gravity, magnetism).",
    "The deep question: is a force needed to keep a body in uniform motion?",
    "Newton's three laws, built on Galileo's work, answer it.",
])

# ============================================================== 4.2 Aristotle's fallacy
aristotle = [
    P("ar-p0", r"The question looks simple but took ages to answer. Galileo's correct answer in the seventeenth century became the "
               r"foundation of Newtonian mechanics and signalled the birth of modern science.", c=["aristotle"]),
    D("ar-d1", "Aristotelian law of motion", r"Aristotle (384–322 B.C.), as part of a larger framework of ideas on motion (most of it now known to be wrong), held that ==an external force is required to keep a body in "
      r"motion==. An arrow, he said, keeps flying because the air behind keeps pushing it.",
      quick="Aristotle: a force is needed to keep a body moving. (Wrong.)", c=["aristotle"]),
    P("ar-p1", r"It is a natural view. A child must keep pulling a toy car to keep it going; let go and it stops. Left to themselves, "
               r"moving things on Earth seem always to come to rest.", c=["aristotle"]),
    BF("phy11-04-extra-push-block", r"The toy car moving uniformly: {{@extra-push-block:force-f|the child's pull $F$}} is exactly balanced by "
       r"{{@extra-push-block:force-f-k|friction $f_k$ from the floor}}, so {{@extra-push-block:net|the net force is zero}} and the car keeps a "
       r"constant velocity. Remove friction and no pull at all would be needed.", c=["flaw"],
       body="car", body_label="", mass=0.5, v0=1, build=True,
       forces=[{"label": "F", "mag": 2, "dir": "right"}, {"label": "f_k", "mag": 2, "dir": "left"},
               {"label": "mg", "mag": 4.9, "dir": "down"}, {"label": "N", "mag": 4.9, "dir": "up"}]),
    T("ar-t1", ["", "Aristotle's reading", "The correct reading"], [
        ["Why does the toy car stop when released?", "nothing is pushing it any more", "**friction** from the floor acts on it, against its motion"],
        ["Why must the child keep pulling?", "motion needs a force to continue", r"to **cancel friction**: {{@extra-push-block:force-f|pull}} and "
         r"{{@extra-push-block:force-f-k|friction}} add to zero net force"],
        ["Net force during uniform motion", "not zero (the pull)", "**zero**: pull and friction balance"],
        ["With no friction at all", "the car still stops", "no pull needed: the car moves on uniformly"],
    ], title="Where Aristotle went wrong", quick="Friction stops moving things; the applied force only cancels friction, so the net force in uniform motion is zero.",
       c=["flaw"]),
    P("ar-p2", r"Opposing forces, **friction** (between solids) and **viscous drag** (in fluids), are always present in everyday life, "
               r"which hid the true law. To find it one has to imagine a world with no friction. That is exactly what Galileo did.",
      c=["flaw"]),
    TRAP("ar-tr1", r"\"A force is needed to keep a body moving\" is the fallacy itself. In practice we apply a force only to **cancel "
                   r"friction**; the **net** force during uniform motion is zero.", quick="Uniform motion: net force zero; applied force just cancels friction.",
         c=["flaw"]),
    CHK("ar-chk", [
        ("A child pulls a toy car so that it moves with constant velocity on a rough floor. The net force on the car is:",
         ["equal to the child's pull", "zero", "equal to the friction", "in the direction of motion"], 1,
         "Constant velocity means zero acceleration: the pull and friction cancel."),
        ("Aristotle's mistake was to:", ["ignore gravity", "ignore the opposing force of friction", "measure speeds wrongly", "use the wrong units"], 1,
         "He treated the effect of friction as a law of motion."),
    ], explain=("Explain the flaw in the Aristotelian law of motion using the example of a toy car.", [
        "The car stops when released because friction from the floor opposes its motion",
        "The child's pull is needed only to cancel this friction",
        "During uniform motion the pull and friction add to zero net force",
        "Without friction no force would be needed: uniform motion needs no net force"])),
]

concepts_42 = {
    "aristotle": con("ar-d1", "Aristotle's view", "A force is needed to keep a body moving (wrong)."),
    "flaw": con("ar-t1", "The flaw", "Friction stops bodies; applied force only cancels it."),
}

NOTE_42 = note("4.2", "1bacdf30-3390-4523-9d4d-f949d4335ee5", "Aristotle’s fallacy", [
    sub("aristotle", "c79c4f2e-8591-4232-9526-52356f247224", "Aristotle's fallacy", aristotle),
], concepts_42, [
    "Aristotle: an external force is needed to keep a body moving.",
    "It matches everyday experience, because friction is everywhere.",
    "A toy car stops because of friction, not because the pull stops.",
    "During uniform motion the applied force only cancels friction: net force zero.",
    "Galileo found the true law by imagining motion without friction.",
])

# ============================================================== 4.3 The law of inertia
galileo = [
    P("ga-p1", r"Galileo (17th century) studied balls on smooth inclined planes and **extrapolated** to the ideal case with no friction.",
      c=["inclines"]),
    BF("phy11-04-fig-4-1a", r"(i) {{@fig-4-1a/a:path|Rolling down the incline}}, the ball speeds up; (ii) {{@fig-4-1a/b:path|rolling up}}, "
       r"it slows down; (iii) {{@fig-4-1a/c:plane|on a level plane}}, the in-between case, it should do neither.", c=["inclines"]),
    T("ga-t1", ["Motion of the ball", "What happens", "Galileo's inference"], [
        [r"{{@fig-4-1a/a:ball|Down a slope}}", "accelerates", "gravity has a part along the motion"],
        [r"{{@fig-4-1a/b:ball|Up a slope}}", "retards (slows down)", "gravity has a part against the motion"],
        [r"{{@fig-4-1a/c:ball|On a level, frictionless plane}}", "the in-between case", "**neither speeds up nor slows down: constant velocity**"],
    ], title="Experiment 1: single inclined planes (Fig. 4.1(a))", quick="Down: speeds up; up: slows; level and frictionless: constant velocity.",
       c=["inclines"]),
    BF("phy11-04-fig-4-1b", r"A ball released on one smooth plane climbs the other to {{@fig-4-1b/a:same-height|the same height}}. Lower the "
       r"second slope ({{@fig-4-1b/b:path|b}}) and it rolls farther; make it horizontal ({{@fig-4-1b/c:path|c}}) and it never stops.",
       c=["double-incline"]),
    L("ga-l1", [
        r"A ball released from rest on one plane rolls down and climbs the other. With smooth planes it reaches **nearly the same "
        r"height** (a little less, never more); with no friction, {{@fig-4-1b/a:same-height|exactly the same height}}.",
        r"Make the second plane less steep: the ball still climbs to the same height, but {{@fig-4-1b/b:path|travels farther}} to do so.",
        r"Make the second plane **horizontal**: it can never reach the height, so {{@fig-4-1b/c:path|it travels an infinite distance}}: its motion never ends.",
    ], style="number", title="Experiment 2: the double inclined plane (Fig. 4.1(b))", quick="Same height on the second plane; horizontal second plane: the ball never stops.",
       c=["double-incline"]),
    D("ga-d1", "Law of inertia (Galileo)", r"The **state of rest** and the **state of uniform linear motion** (constant velocity) are "
      r"**equivalent**: in both, ==no net force acts==. A net force is **not** needed to keep a body in uniform motion; we push in practice "
      r"only to cancel friction.", quick="Rest and uniform motion are equivalent: both need zero net force.", c=["inertia"]),
    D("ga-d2", "Inertia", r"The property of a body by which it **resists any change** in its state of rest or of uniform motion. If the net "
      r"external force is zero, a body at rest stays at rest and a moving body keeps moving with the same velocity.",
      quick="Inertia = resistance to change of the state of rest or uniform motion.", c=["inertia"]),
    TRAP("ga-tr1", r"In practice the ball on the horizontal plane **does** stop, because friction can never be removed completely. That does "
                   r"not disprove the law of inertia: it shows that friction is a force.", quick="Real balls stop because of friction, not because motion needs force.",
         c=["inertia"]),
    CHK("ga-chk", [
        ("In Galileo's ideal double-incline experiment, the second plane is made horizontal. The ball:", ["stops at the bottom",
          "rises to half the height", "moves on forever with constant velocity", "returns to its starting point"], 2,
         "It can never regain its height, so it never stops: uniform motion needs no force."),
        ("A ball released from height h on a smooth incline climbs a second, less steep smooth incline. It rises to:",
         ["less than h", "exactly h, travelling a longer distance", "more than h", "exactly h, travelling a shorter distance"], 1,
         "With no friction the final height equals the initial height; a gentler slope means a longer path."),
    ], explain=("How did Galileo's double inclined plane lead to the law of inertia?", [
        "On smooth planes the ball climbs the second plane to (nearly) the height it started from",
        "Lowering the slope of the second plane makes it travel farther to reach that height",
        "With a horizontal second plane it can never reach that height, so it never stops",
        "So uniform motion continues without any force: rest and uniform motion are equivalent"])),
]

indian = [
    P("ia-p1", r"Ancient Indian thinkers built an elaborate system of ideas about motion. Some of them came close to modern concepts.",
      level="more", c=["indian-ideas"]),
    T("ia-t1", ["Idea", "Meaning", "Modern counterpart"], [
        ["*nodan*", "force of continuous pressure (wind on a sail)", "a steady push"],
        ["*abhighat*", "impact (a potter's rod striking the wheel)", "an impulsive force"],
        ["*sanskara*", "persistent tendency: to keep moving in a straight line (*vega*) or to restore the shape of an elastic body", "inertia; elastic restoring force"],
        ["*vega*", "persistent tendency to move in a straight line, opposed by contact with objects and the air", "**inertia**, opposed by friction and air resistance"],
        ["transmitted force", "force passed on by a string, rod, etc.", "tension"],
        ["*patan*, *bhraman*, *spandan*", "falling, rotating and vibrating motion of a falling leaf", "translation, rotation, vibration"],
        ["*tatkaliki gati* (Bhaskara, 1150 A.D.)", "instantaneous motion", "instantaneous velocity (calculus)"],
    ], title="Ideas on motion in ancient Indian science", quick="Vega ≈ inertia; tatkaliki gati (Bhaskara) ≈ instantaneous velocity.",
       level="more", c=["indian-ideas"]),
    P("ia-p2", r"They also understood that the different motions of an extended body arise from the translational motions of its "
               r"particles, that position can be given by distances along three axes, and that a **wave** (transmitted vibration) differs "
               r"from a **current** (water itself flowing). There was considerable attention to measuring motion and to units of length "
               r"and time.", level="more", c=["indian-ideas"]),
    CHK("ia-chk", [
        ("The Vaisesika concept closest to inertia is:", ["nodan", "abhighat", "vega", "spandan"], 2,
         "Vega: the tendency to keep moving in a straight line, opposed by contact with objects."),
        ("Bhaskara's 'tatkaliki gati' anticipated:", ["the law of gravitation", "instantaneous velocity", "the third law", "friction"], 1,
         "Instantaneous motion, the idea behind instantaneous velocity."),
    ]),
]

concepts_43 = {
    "inclines": con("ga-t1", "Galileo's inclines", "Down: accelerates; up: retards; level frictionless: constant velocity."),
    "double-incline": con("ga-l1", "Double inclined plane", "Same height; horizontal second plane: never stops."),
    "inertia": con("ga-d2", "Inertia", "Resistance to change of rest or uniform motion; no net force needed to keep moving."),
    "indian-ideas": con("ia-t1", "Ancient Indian ideas", "Vega ≈ inertia; tatkaliki gati ≈ instantaneous velocity."),
}

NOTE_43 = note("4.3", "fb377e0b-e192-48a8-8bee-47a33d91632b", "The law of inertia", [
    sub("galileo-inertia", "f1bc7508-79d9-4625-aa69-872540c345ab", "Galileo's experiments and the law of inertia", galileo),
    sub("indian-ideas", "70eea25a-64fd-465d-9c86-4b1e87f8045d", "Ideas on motion in ancient Indian science", indian),
], concepts_43, [
    "Down an incline a ball speeds up; up an incline it slows; on a level frictionless plane its velocity stays constant.",
    "Double incline: the ball regains its height; with a horizontal second plane it never stops.",
    "Rest and uniform linear motion are equivalent: both have zero net force.",
    "Inertia: a body resists any change in its state of rest or uniform motion.",
    "Real balls stop because of friction, which can never be fully removed.",
    "Vega (Vaisesika) was close to inertia; Bhaskara's tatkaliki gati anticipated instantaneous velocity.",
])

# ============================================================== 4.4 Newton's first law
first = [
    D("fl-d1", "Newton's first law of motion", r"*Every body continues to be in its state of rest or of uniform motion in a straight line "
      r"unless compelled by some external force to act otherwise.* In short: ==if the net external force on a body is zero, its "
      r"acceleration is zero==.", r"\mathbf{F}_{\text{net}} = \mathbf{0} \iff \mathbf{a} = \mathbf{0}",
      quick=r"First law: $\mathbf{F}_{\text{net}} = \mathbf{0} \Leftrightarrow \mathbf{a} = \mathbf{0}$ (rest or uniform straight-line motion).",
      c=["first-law"]),
    T("fl-t1", ["We know…", "So the first law tells us…", "Example"], [
        ["the net force is zero", "the acceleration is zero", "a spaceship far from all stars with its rockets off moves with uniform velocity"],
        ["the body is not accelerating", "the net force must be zero", "a book at rest on a table: its weight and the table's push cancel"],
    ], title="Two ways the first law is used", quick="Zero net force ⇒ no acceleration; and no acceleration ⇒ zero net force.", c=["using-first-law"]),
    BF("phy11-04-fig-4-2", r"(a) A book at rest: its {{@fig-4-2/a:force-w|weight $W$}} and {{@fig-4-2/a:force-r|the table's normal force $R$}} "
       r"cancel. (b) A car at constant velocity: again {{@fig-4-2/b:net|the net force is zero}}.", c=["using-first-law"]),
    P("fl-p1", r"Look at the book carefully. On Earth nothing is free of force: the book has {{@fig-4-2/a:force-w|its weight $W$}} downward "
               r"and {{@fig-4-2/a:force-r|the normal force $R$}} from the table upward. $R$ is a **self-adjusting** force; we do not know "
               r"it beforehand. We **observe** that the book is at rest, so by the first law the net force is zero, and therefore $R = W$.",
      c=["using-first-law"]),
    TRAP("fl-tr1", r"\"Since $W = R$, the forces cancel and the book is at rest\" reverses the logic. The correct reasoning: **the book is "
                   r"observed to be at rest**, so by the first law the net force is zero, which **implies** $R$ is equal and opposite to $W$.",
         quick=r"Rest observed ⇒ net force zero ⇒ $R = W$, not the other way round.", c=["using-first-law"]),
    P("fl-p2", r"**A car starting from rest** must accelerate, so a **net external** force must act on it. No internal force (engine, "
               r"pistons) can accelerate the car as a whole. The only external horizontal force is **friction** from the road on the tyres. "
               r"Once {{@fig-4-2/b:body|the car}} moves at constant velocity, the net external force is again zero.",
      c=["external-force"]),
    L("fl-l1", [
        r"**Bus starts suddenly:** with no friction at all you would stay put while the floor slipped forward under you. With moderate "
        r"friction, it carries your feet forward with the bus, but the rest of your body tends to stay where it was "
        r"(inertia), so relative to the bus you are thrown **backward**. Then your muscles bring the body along.",
        r"**Bus stops suddenly:** friction stops your feet with the bus; the upper body keeps moving forward (inertia): you are thrown **forward**.",
        "In both cases the body is not rigid: different parts can move relative to each other for a moment.",
    ], title="Inertia in a bus", quick="Bus starts: thrown backward; bus stops: thrown forward (inertia of the upper body).", c=["inertia-examples"]),
    EX("fl-ex1", r"**Example 4.1** An astronaut accidentally gets separated from his small spaceship, which is accelerating in "
                 r"interstellar space at 100 m s$^{-2}$. What is his acceleration the instant after he is outside? (No nearby stars.)", [
        "Once outside, nothing pushes him: no nearby stars, and the small spaceship's gravitational pull is negligible.",
        r"So the net force on him is zero, and by the first law **his acceleration is zero**.",
        "He keeps the velocity he had at the moment of separation; the ship accelerates away from him.",
    ], c=["first-law"]),
    TOP("fl-top", "Why does a passenger in a bus that starts suddenly fall backward?", "Because the bus pushes him backward.",
        r"No force pushes him backward. Friction accelerates his feet with the bus, while his upper body, by inertia, stays in its "
        r"state of rest. Relative to the bus he therefore tilts backward, until muscular forces bring the upper body along.",
        r"The topper says there is **no** backward force and explains the motion as inertia, relative to the bus.", c=["inertia-examples"]),
    CHK("fl-chk", [
        ("A body moves with constant velocity. The net force on it is:", ["in the direction of motion", "zero", "opposite to the motion", "equal to its weight"], 1,
         "Constant velocity means zero acceleration, so zero net force."),
        ("What accelerates a car starting from rest on a road?", ["the engine's internal forces", "friction from the road on the tyres",
          "the car's inertia", "air pressure"], 1, "Only an external force can accelerate the car as a whole; along the road that is friction."),
        (r"An astronaut leaves a spaceship accelerating at 100 m/s$^2$ in empty space. His acceleration just after is:", [r"100 m/s$^2$", r"9.8 m/s$^2$", "zero", r"$-100$ m/s$^2$"], 2,
         "No force acts on him, so by the first law his acceleration is zero."),
    ], explain=("A book lies at rest on a table. State the correct reasoning that relates its weight W and the normal force R.", [
        "We observe that the book is at rest, so its acceleration is zero",
        "By the first law, the net external force on it must be zero",
        "The only forces are W (down) and R (up)",
        "So R must be equal and opposite to W; this follows from the observation, not the other way round"])),
]

concepts_44 = {
    "first-law": con("fl-d1", "First law", "Zero net force ⇔ zero acceleration."),
    "using-first-law": con("fl-t1", "Using the first law", "Known force ⇒ motion; observed motion ⇒ net force."),
    "external-force": con("fl-p2", "Only external forces accelerate", "A car is accelerated by road friction, not its engine directly."),
    "inertia-examples": con("fl-l1", "Inertia in a bus", "Start: thrown back; stop: thrown forward."),
}

NOTE_44 = note("4.4", "e982676b-e2f5-418e-b3bf-c5161493578c", "Newton’s first law of motion", [
    sub("first-law", "cc6140ed-3644-483d-b2aa-45116d5c5155", "Newton's first law of motion", first),
], concepts_44, [
    "First law: a body stays at rest or in uniform straight-line motion unless an external force acts.",
    r"Equivalent form: net external force zero $\Leftrightarrow$ acceleration zero.",
    "Use it both ways: known zero force ⇒ no acceleration; observed no acceleration ⇒ zero net force.",
    "Book on a table: observed rest ⇒ R = W (not the reverse).",
    "Only an external force (road friction) can accelerate a car as a whole.",
    "Bus starts: you are thrown backward; bus stops: forward. Both are inertia.",
])
