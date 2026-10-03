from build import *

# ============================================================== 5.1 Introduction
meaning = [
    P("in-p1", r"In daily speech, *work*, *energy* and *power* mean effort, stamina and strength. In physics each word has "
               r"==one precise, measurable meaning==, and the three are tightly linked: **energy** is the capacity to do "
               r"**work**, and **power** is how fast that work is done.", c=["three-words"]),
    T("in-t1", ["Word", "Everyday meaning", "Meaning in physics"], [
        ["**Work**", "Any effort: studying, painting, carrying bricks", r"Done **by a force** when the body it acts on is displaced along the force: $W = Fd\cos\theta$"],
        ["**Energy**", "Stamina, the capacity to keep going", "The **capacity to do work**; measured in joules (J)"],
        ["**Power**", "Strength; a *powerful* punch", "The **rate of doing work**, $P = W/t$; a powerful punch delivers energy *fast*, which is close to the physics meaning"],
    ], title="Same words, sharper meanings", quick="Work: force × displacement along it. Energy: capacity to do work. Power: rate of doing work.",
       c=["three-words"]),
    L("in-l1", [
        "**Work** and the **work-energy theorem**: what a force does to a body's speed.",
        "**Energy** in two forms: **kinetic** (motion) and **potential** (position or configuration), and when their sum is **conserved**.",
        "**Power**: how quickly work is done.",
        "**Collisions**: momentum and energy applied to bodies that hit each other.",
    ], style="number", title="What this chapter builds, in order", c=["chapter-map"]),
    TRAP("in-tr1", r"A person holding a heavy suitcase **still** gets tired, yet does **no work** on the suitcase in physics: "
                   r"its displacement is zero. The tiredness comes from muscles alternately contracting and relaxing, which "
                   r"uses up the body's internal energy.", quick="No displacement → no work, however tiring.", c=["three-words"]),
    CHK("in-chk", [
        ("Which of these is closest to the physics meaning of power?",
         ["the strength of a person", "the energy a body has", "how fast work is done", "the force applied"], 2,
         "Power is the rate of doing work, P = W/t."),
        ("Energy, in physics, is best described as:",
         ["the capacity to do work", "the rate of doing work", "a force times a time", "a vector along the motion"], 0,
         "A body with energy can do work; energy and work share the unit joule."),
    ]),
]

dot = [
    P("sp-p0", r"Work multiplies two **vectors**, force and displacement, and gives a **scalar**. The tool for this is the "
               r"**scalar (dot) product**. (The other way to multiply vectors, the vector product, comes in Chapter 6.)", c=["dot-def"]),
    D("sp-d1", "Scalar (dot) product", r"For two vectors $\mathbf{A}$ and $\mathbf{B}$ with angle $\theta$ between them, "
      r"$\mathbf{A}\cdot\mathbf{B} = AB\cos\theta$. Since $A$, $B$ and $\cos\theta$ are all scalars, the dot product is a "
      r"**scalar**: it has a size and a sign but **no direction**.", r"\mathbf{A}\cdot\mathbf{B} = AB\cos\theta",
      quick=r"$\mathbf{A}\cdot\mathbf{B} = AB\cos\theta$, a scalar.", c=["dot-def"]),
    F("fig-dot", "dot_product", {"A": 4, "B": 3, "theta": 50, "show": "both"},
      r"The scalar product and the two projections (Fig. 5.1). Move $\theta$ past $90^\circ$ and watch $\mathbf{A}\cdot\mathbf{B}$ turn negative.", c=["dot-geometry"]),
    P("sp-p1", r"Geometrically there are two equal ways to read $AB\cos\theta$: $\mathbf{A}\cdot\mathbf{B} = A\,(B\cos\theta) = B\,(A\cos\theta)$. "
               r"Here {{fig-dot.proj-b|$B\cos\theta$ is the projection of $\mathbf{B}$ onto $\mathbf{A}$}}, and "
               r"{{fig-dot.proj-a|$A\cos\theta$ is the projection of $\mathbf{A}$ onto $\mathbf{B}$}}. So the dot product is "
               r"==the magnitude of one vector times the component of the other along it==.", c=["dot-geometry"]),
    T("sp-t1", ["Property", "Statement"], [
        ["Commutative", r"$\mathbf{A}\cdot\mathbf{B} = \mathbf{B}\cdot\mathbf{A}$"],
        ["Distributive", r"$\mathbf{A}\cdot(\mathbf{B}+\mathbf{C}) = \mathbf{A}\cdot\mathbf{B} + \mathbf{A}\cdot\mathbf{C}$"],
        ["Scalar multiple", r"$\mathbf{A}\cdot(\lambda\mathbf{B}) = \lambda(\mathbf{A}\cdot\mathbf{B})$, $\lambda$ real"],
        ["Same unit vectors", r"$\hat{i}\cdot\hat{i} = \hat{j}\cdot\hat{j} = \hat{k}\cdot\hat{k} = 1$"],
        ["Different unit vectors", r"$\hat{i}\cdot\hat{j} = \hat{j}\cdot\hat{k} = \hat{k}\cdot\hat{i} = 0$"],
        ["A vector with itself", r"$\mathbf{A}\cdot\mathbf{A} = A^2$ (since $\cos 0 = 1$)"],
        ["Perpendicular vectors", r"$\mathbf{A}\cdot\mathbf{B} = 0$ (since $\cos 90^\circ = 0$)"],
    ], title="Rules of the dot product", quick=r"Commutative and distributive; $\hat{i}\cdot\hat{i} = 1$, $\hat{i}\cdot\hat{j} = 0$; $\mathbf{A}\cdot\mathbf{A} = A^2$; perpendicular gives 0.", c=["dot-rules"]),
    DER("sp-der", "Dot product from components", r"$\mathbf{A} = A_x\hat{i} + A_y\hat{j} + A_z\hat{k}$ and $\mathbf{B} = B_x\hat{i} + B_y\hat{j} + B_z\hat{k}$",
        [(r"\mathbf{A}\cdot\mathbf{B} = (A_x\hat{i} + A_y\hat{j} + A_z\hat{k})\cdot(B_x\hat{i} + B_y\hat{j} + B_z\hat{k})", "write both vectors in components"),
         (r"= A_xB_x(\hat{i}\cdot\hat{i}) + A_xB_y(\hat{i}\cdot\hat{j}) + \dots \text{ (9 terms)}", "multiply out with the distributive law"),
         (r"\hat{i}\cdot\hat{i} = 1,\quad \hat{i}\cdot\hat{j} = 0", "the six cross terms vanish; the three like terms stay")],
        r"\mathbf{A}\cdot\mathbf{B} = A_xB_x + A_yB_y + A_zB_z", quick=r"$\mathbf{A}\cdot\mathbf{B} = A_xB_x + A_yB_y + A_zB_z$; $A^2 = A_x^2 + A_y^2 + A_z^2$.",
        c=["dot-components"]),
    T("sp-t2", [r"Angle $\theta$", r"$\cos\theta$", r"Sign of $\mathbf{A}\cdot\mathbf{B}$"], [
        ["$0^\\circ \\le \\theta < 90^\\circ$", "positive", "**positive** (largest, $AB$, at $0^\\circ$)"],
        ["$\\theta = 90^\\circ$", "0", "**zero**: the vectors are perpendicular"],
        ["$90^\\circ < \\theta \\le 180^\\circ$", "negative", "**negative** (most negative, $-AB$, at $180^\\circ$)"],
    ], title="The sign comes from the angle", quick=r"$\theta < 90^\circ$ positive, $\theta = 90^\circ$ zero, $\theta > 90^\circ$ negative.", c=["dot-sign"]),
    EX("sp-ex1", r"**Example 5.1** Find the angle between force $\mathbf{F} = (3\hat{i} + 4\hat{j} - 5\hat{k})$ unit and displacement "
                 r"$\mathbf{d} = (5\hat{i} + 4\hat{j} + 3\hat{k})$ unit. Also find the projection of $\mathbf{F}$ on $\mathbf{d}$.", [
        r"Dot product from components: $\mathbf{F}\cdot\mathbf{d} = 3(5) + 4(4) + (-5)(3) = 16$ unit.",
        r"Magnitudes: $F^2 = 9 + 16 + 25 = 50$ and $d^2 = 25 + 16 + 9 = 50$, so $F = d = \sqrt{50}$.",
        r"Angle: $\cos\theta = \dfrac{\mathbf{F}\cdot\mathbf{d}}{Fd} = \dfrac{16}{\sqrt{50}\sqrt{50}} = \dfrac{16}{50} = 0.32$, so $\theta = \cos^{-1}0.32$.",
        r"Projection of $\mathbf{F}$ on $\mathbf{d}$: $F\cos\theta = \dfrac{\mathbf{F}\cdot\mathbf{d}}{d} = \dfrac{16}{\sqrt{50}} \approx 2.26$ unit.",
    ], c=["dot-components"]),
    TIP("sp-tip", r"To find an angle between two vectors given in components, always go through $\cos\theta = \dfrac{\mathbf{A}\cdot\mathbf{B}}{AB}$: "
                  r"the dot product from components on top, the two magnitudes below."),
    TRAP("sp-tr1", r"$\mathbf{A}\cdot\mathbf{B}$ is **not** $AB$ unless the vectors are parallel, and it has **no direction**: never draw an arrow for it.",
         quick=r"$\mathbf{A}\cdot\mathbf{B} = AB$ only when $\theta = 0$; it is a scalar.", c=["dot-def"]),
    CHK("sp-chk", [
        (r"If $\mathbf{A}\cdot\mathbf{B} = 0$ and neither vector is zero, the angle between them is:", ["0°", "45°", "90°", "180°"], 2,
         r"$\cos\theta = 0$ only at $90^\circ$: the vectors are perpendicular."),
        (r"$(2\hat{i} + 3\hat{j})\cdot(4\hat{i} - \hat{j})$ equals:", ["5", "11", "8", "−3"], 0,
         r"$2\times4 + 3\times(-1) = 8 - 3 = 5$."),
    ], explain=(r"Explain why $\mathbf{A}\cdot\mathbf{B}$ can be read as the magnitude of $\mathbf{A}$ times the component of $\mathbf{B}$ along $\mathbf{A}$.", [
        r"$\mathbf{A}\cdot\mathbf{B} = AB\cos\theta$, which can be grouped as $A\,(B\cos\theta)$",
        r"$B\cos\theta$ is the projection (component) of $\mathbf{B}$ onto the direction of $\mathbf{A}$",
        r"So $\mathbf{A}\cdot\mathbf{B}$ is the length of $\mathbf{A}$ times how much of $\mathbf{B}$ lies along it",
        r"By symmetry it is also $B$ times the component of $\mathbf{A}$ along $\mathbf{B}$"])),
]

intro_concepts = {
    "three-words": con("in-t1", "Work, energy and power in physics", "Work = F d cos θ; energy = capacity to do work; power = rate of work."),
    "chapter-map": con("in-l1", "Plan of the chapter", "Work → energy (kinetic, potential, conservation) → power → collisions."),
    "dot-def": con("sp-d1", "Scalar product", "A·B = AB cos θ, a scalar with no direction."),
    "dot-geometry": con("sp-p1", "Projections", "A·B = A(B cos θ) = B(A cos θ)."),
    "dot-rules": con("sp-t1", "Rules of the dot product", "Commutative, distributive; i·i = 1, i·j = 0; A·A = A²."),
    "dot-components": con("sp-der", "Dot product in components", "A·B = AxBx + AyBy + AzBz."),
    "dot-sign": con("sp-t2", "Sign of the dot product", "Positive below 90°, zero at 90°, negative above 90°."),
}

NOTE_51 = note("5.1", "dad51772-0a48-40e7-8d9d-a15691e4f415", "Introduction", [
    sub("everyday-vs-physics", "ec3fbec4-81c8-4c76-b842-89e9ffcb7e22", "Everyday versus physics meaning of work, energy and power", meaning),
    sub("scalar-product", "f6586c3e-f6a2-4de7-88fc-596052de95dd", "The scalar product (dot product)", dot),
], intro_concepts, [
    "Physics gives *work*, *energy* and *power* precise meanings: work by a force, energy = capacity to do work, power = rate of work.",
    r"Scalar product: $\mathbf{A}\cdot\mathbf{B} = AB\cos\theta$, a scalar with no direction.",
    r"Read it as $A(B\cos\theta)$ or $B(A\cos\theta)$: one magnitude times the other's projection.",
    r"Components: $\mathbf{A}\cdot\mathbf{B} = A_xB_x + A_yB_y + A_zB_z$; $\hat{i}\cdot\hat{i} = 1$, $\hat{i}\cdot\hat{j} = 0$.",
    r"Sign from the angle: positive below $90^\circ$, zero at $90^\circ$, negative above.",
    r"Angle between vectors: $\cos\theta = \mathbf{A}\cdot\mathbf{B}/(AB)$.",
])

# ============================================================== 5.2 Work-energy theorem
derive = [
    P("we-p0", r"The work-energy theorem is not a new law: it comes straight out of a kinematic equation you already know. "
               r"Follow how it appears.", c=["we-derivation"]),
    DER("we-der1", "From kinematics to the work-energy relation (one dimension)",
        r"constant acceleration $a$; initial speed $u$, final speed $v$, distance $s$",
        [(r"v^2 - u^2 = 2as", "third equation of motion (Chapter 2), constant acceleration"),
         (r"\tfrac{1}{2}mv^2 - \tfrac{1}{2}mu^2 = mas", "multiply both sides by m/2"),
         (r"ma = F", "Newton's second law"),
         (r"\tfrac{1}{2}mv^2 - \tfrac{1}{2}mu^2 = Fs", "so the right side is force × distance")],
        r"\tfrac{1}{2}mv^2 - \tfrac{1}{2}mu^2 = Fs", quick=r"$v^2 - u^2 = 2as$, times $m/2$ and with $F = ma$: $\tfrac{1}{2}mv^2 - \tfrac{1}{2}mu^2 = Fs$.",
        c=["we-derivation"]),
    DER("we-der2", "The same in three dimensions (vectors)", r"acceleration $\mathbf{a}$ and displacement $\mathbf{d}$ as vectors",
        [(r"v^2 - u^2 = 2\,\mathbf{a}\cdot\mathbf{d}", "the vector form of the same kinematic relation"),
         (r"\tfrac{1}{2}mv^2 - \tfrac{1}{2}mu^2 = m\,\mathbf{a}\cdot\mathbf{d}", "multiply by m/2"),
         (r"m\mathbf{a} = \mathbf{F}", "Newton's second law")],
        r"\tfrac{1}{2}mv^2 - \tfrac{1}{2}mu^2 = \mathbf{F}\cdot\mathbf{d}", quick=r"In 3D: $\tfrac{1}{2}mv^2 - \tfrac{1}{2}mu^2 = \mathbf{F}\cdot\mathbf{d}$.",
        c=["we-derivation"]),
    P("we-p1", r"Look at the two sides. The left side is the change in **half the mass times the square of the speed**. "
               r"The right side is the **displacement times the component of the force along it**. Each side deserves a name, "
               r"which is exactly how *kinetic energy* and *work* are defined.", c=["we-derivation"]),
    CHK("we-chk1", [
        ("The work-energy relation for constant force follows from:",
         [r"$v = u + at$ and Newton's third law", r"$v^2 - u^2 = 2as$ and Newton's second law", r"$s = ut + \tfrac{1}{2}at^2$ alone", "conservation of momentum"], 1,
         r"Multiply $v^2 - u^2 = 2as$ by $m/2$ and use $F = ma$."),
        (r"In $\tfrac{1}{2}mv^2 - \tfrac{1}{2}mu^2 = \mathbf{F}\cdot\mathbf{d}$, the right side is:",
         ["the change in kinetic energy", "the force times the time", "the work done by the force", "the power"], 2,
         "Displacement times the component of force along it is the work done."),
    ]),
]

defs = [
    D("wd-d1", "Kinetic energy (K)", r"Half the mass times the square of the speed: $K = \tfrac{1}{2}mv^2$. It is the energy a body has "
      r"**because it moves**; a scalar, never negative.", r"K = \tfrac{1}{2}mv^2", quick=r"$K = \tfrac{1}{2}mv^2$; scalar, $\ge 0$.", c=["ke-def"]),
    D("wd-d2", "Work (W)", r"**Work is done by a force on a body over a certain displacement.** It equals the displacement times the "
      r"component of the force along the displacement: $W = \mathbf{F}\cdot\mathbf{d}$.", r"W = \mathbf{F}\cdot\mathbf{d}",
      quick=r"$W = \mathbf{F}\cdot\mathbf{d}$: done *by a force*, *on a body*, *over a displacement*.", c=["work-def"]),
    L("wd-l1", [
        "**By which force?** Work always belongs to a particular force (gravity, friction, your push) or to the net force.",
        "**On which body?** The same force can do work on one body and none on another.",
        "**Over which displacement?** No displacement, no work.",
    ], title="Three questions every work statement must answer", quick="Work: by which force, on which body, over which displacement.",
       c=["work-def"]),
    TRAP("wd-tr1", r"\"Calculate the work done\" is incomplete on its own. Always settle **which force** (or group of forces) does the "
                   r"work on **which body** over **which displacement**.", quick="Always name the force, the body and the displacement.",
         c=["work-def"]),
    CHK("wd-chk", [
        ("Which statement about kinetic energy is correct?",
         ["it can be negative when the body moves backwards", "it is a vector along the velocity",
          "it is a scalar that is never negative", "it depends only on the mass"], 2, r"$K = \tfrac{1}{2}mv^2 \ge 0$ and has no direction."),
        ("A body's speed doubles. Its kinetic energy becomes:", ["twice", "half", "the same", "four times"], 3, r"$K \propto v^2$, so $2^2 = 4$ times."),
    ]),
]

theorem = [
    FX("wt-fx", "Work-energy (WE) theorem", r"K_f - K_i = W",
       quick=r"$K_f - K_i = W_{\text{net}}$: change in kinetic energy = work by the net force.",
       where=[["K_f", "final kinetic energy"], ["K_i", "initial kinetic energy"], ["W", "work done by the **net** force (all forces together)"]],
       note="The change in kinetic energy of a particle is equal to the work done on it by the net force.", c=["we-theorem"]),
    L("wt-l1", [
        "Choose the body and its start and end points.",
        "List **every** force on it (gravity, normal force, friction, air resistance, applied forces).",
        "Find the work done by each force over the displacement (sign included).",
        r"Add them: $W_{\text{net}} = W_1 + W_2 + \dots$",
        r"Set $W_{\text{net}} = K_f - K_i$ and solve for the unknown.",
    ], style="number", title="Using the theorem, step by step", c=["we-method"]),
    P("wt-p1", r"The theorem is powerful because you can use it **without knowing the force in detail**. In the raindrop below, the "
               r"air's resistive force is unknown at every instant, yet its total work follows from the change in kinetic energy.",
      c=["we-method"]),
    EX("wt-ex1", r"**Example 5.2** A raindrop of mass $1.00$ g falls from a height of $1.00$ km and hits the ground at $50.0$ m s$^{-1}$. "
                 r"(a) What is the work done by gravity? (b) What is the work done by the unknown resistive force? ($g = 10$ m s$^{-2}$)", [
        r"Change in kinetic energy (starting from rest): $\Delta K = \tfrac{1}{2}mv^2 - 0 = \tfrac{1}{2}\times10^{-3}\times50\times50 = 1.25$ J.",
        r"(a) Work by gravity: $W_g = mgh = 10^{-3}\times10\times10^{3} = 10.0$ J.",
        r"(b) WE theorem: $\Delta K = W_g + W_r$, so $W_r = \Delta K - W_g = 1.25 - 10 = -8.75$ J.",
        r"$W_r$ is **negative**: the resistive force opposes the motion and takes most of the energy gravity supplies.",
    ], c=["we-theorem"]),
    F("fig-rain", "energy_bars", {"states": [{"label": "start (1 km up)", "K": 0, "U": 10}, {"label": "at the ground", "K": 1.25, "U": 0, "Q": 8.75}]},
      "Where the raindrop's 10 J goes: only 1.25 J becomes kinetic energy; 8.75 J is taken by air resistance.", c=["we-theorem"]),
    TRAP("wt-tr1", r"The $W$ in the theorem is the work by the **net** force. Using the work of just one force (say, only gravity) "
                   r"gives a wrong $\Delta K$ whenever other forces also do work.", quick=r"$\Delta K$ = work by **all** forces together.",
         c=["we-theorem"]),
    TOP("wt-top", "A body slows down on a rough floor. Use the WE theorem to say what the friction did.",
        "Friction did work, so energy changed.",
        r"The kinetic energy decreased, so $W_{\text{net}} = K_f - K_i < 0$. Gravity and the normal force do no work on a horizontal "
        r"floor, so the negative work is friction's: it acts opposite to the displacement ($\theta = 180^\circ$).",
        r"The topper names the sign of $\Delta K$, rules out the other forces, and gives friction's angle.", c=["we-theorem"]),
    CHK("wt-chk", [
        ("A 2 kg body speeds up from 2 m/s to 4 m/s. The work done by the net force is:", ["12 J", "4 J", "8 J", "16 J"], 0,
         r"$\Delta K = \tfrac{1}{2}\times2\times(16 - 4) = 12$ J."),
        ("In Example 5.2, the work done by the resistive force is negative because:",
         ["gravity does negative work", "the drop's kinetic energy decreases", "the force opposes the motion", "the drop starts at rest"], 2,
         r"A force opposite to the displacement does negative work ($\theta = 180^\circ$)."),
    ], explain=("State the work-energy theorem and explain why it lets you find the work of an unknown force.", [
        r"$K_f - K_i = W$, where $W$ is the work done by the net force",
        "W is the sum of the works of all the forces on the body",
        r"If the speeds are known, $\Delta K$ is known",
        "Subtract the works of the known forces to get the unknown one (e.g. air resistance)"])),
]

we_concepts = {
    "we-derivation": con("we-der1", "Where the theorem comes from", "v² − u² = 2as × m/2 with F = ma."),
    "ke-def": con("wd-d1", "Kinetic energy", "K = ½mv², scalar, never negative."),
    "work-def": con("wd-d2", "Definition of work", "W = F·d: by a force, on a body, over a displacement."),
    "we-theorem": con("wt-fx", "Work-energy theorem", "Kf − Ki = work by the net force."),
    "we-method": con("wt-l1", "Using the WE theorem", "List all forces, add their works, equate to ΔK."),
}

NOTE_52 = note("5.2", "58c5cbeb-7362-4b84-98f8-5686bafc4e71", "Notions of work and kinetic energy: the work-energy theorem", [
    sub("we-derivation", "7f06e34d-04cf-4d09-b410-a72fa2195f3e", "Derivation of the work-energy relation", derive),
    sub("work-ke-definitions", "d758f7dc-98f1-408b-8d59-14232fcba146", "Definitions of work and kinetic energy", defs),
    sub("we-theorem-constant", "b79154a5-2d71-462b-84c8-e2a750e96d1f", "Work-energy theorem for a constant force", theorem),
], we_concepts, [
    r"From $v^2 - u^2 = 2as$ and $F = ma$: $\tfrac{1}{2}mv^2 - \tfrac{1}{2}mu^2 = Fs$; in 3D the right side is $\mathbf{F}\cdot\mathbf{d}$.",
    r"Kinetic energy $K = \tfrac{1}{2}mv^2$: a scalar, never negative.",
    r"Work $W = \mathbf{F}\cdot\mathbf{d}$: done by a force, on a body, over a displacement.",
    r"WE theorem: $K_f - K_i = W$, with $W$ the work by the **net** force.",
    r"Use it to find the work of an unknown force: raindrop, $W_r = \Delta K - W_g = -8.75$ J.",
    "Doubling the speed makes the kinetic energy four times.",
])

# ============================================================== 5.3 Work
formula = [
    D("wk-d1", "Work done by a constant force", r"The product of the **component of the force in the direction of the displacement** "
      r"and the **magnitude of the displacement**: $W = (F\cos\theta)\,d = \mathbf{F}\cdot\mathbf{d}$.", r"W = (F\cos\theta)\,d = \mathbf{F}\cdot\mathbf{d}",
      quick=r"$W = Fd\cos\theta$; only the force's component along $\mathbf{d}$ works.", c=["work-formula"]),
    F("fig-work", "work_force", {"F": 50, "theta": 30, "d": 4},
      r"A constant force $F$ at angle $\theta$ moves the block through $d$ (Fig. 5.2). Slide $\theta$ from $0^\circ$ to $180^\circ$ and watch the work change sign.",
      c=["work-formula"]),
    P("wk-p1", r"Split the {{fig-work.force|force}} into two parts. The part {{fig-work.along|$F\cos\theta$, along the displacement}}, "
               r"does all the work. The part {{fig-work.perp|$F\sin\theta$, perpendicular to it}}, does **none**: it neither speeds up "
               r"nor slows down the motion along {{fig-work.displacement|the displacement}}.", c=["work-components"]),
    FX("wk-fx", "Work by a constant force", r"W = Fd\cos\theta",
       quick=r"$W = Fd\cos\theta$, joules; $\theta$ is the angle between $\mathbf{F}$ and $\mathbf{d}$.",
       where=[["F", "magnitude of the force (N)"], ["d", "magnitude of the displacement (m)"], [r"\theta", r"angle **between** $\mathbf{F}$ and $\mathbf{d}$"]],
       note=r"Measure $\theta$ between the force and the displacement, not between the force and the floor.", c=["work-formula"]),
    CHK("wk-chk1", [
        ("A 50 N force at 60° to the displacement moves a box 4 m. The work done is:", ["200 J", "173 J", "100 J", "0 J"], 2,
         r"$W = 50\times4\times\cos60^\circ = 200\times0.5 = 100$ J."),
        ("Which part of an applied force does work on a block moving along the floor?",
         ["the component along the displacement", "the component perpendicular to it", "both components equally", "neither"], 0,
         r"Only $F\cos\theta$, the component along $\mathbf{d}$, does work."),
    ]),
]

signs = [
    T("ws-t1", ["Case", "Why W = 0", "Textbook example"], [
        ["**No displacement** ($d = 0$)", r"$W = Fd\cos\theta$ with $d = 0$", "Pushing a rigid wall; a weightlifter holding 150 kg steadily on his shoulder for 30 s"],
        ["**No force** ($F = 0$)", "nothing to do work", "A block sliding on a smooth table: no horizontal force, yet a large displacement"],
        [r"**Force ⟂ displacement** ($\theta = 90^\circ$)", r"$\cos 90^\circ = 0$", "Gravity on a block moving on a horizontal table; the earth's pull on the moon in a circular orbit"],
    ], title="Three ways the work is zero", quick="W = 0 when d = 0, F = 0, or F ⟂ d.", c=["zero-work"]),
    F("fig-carry", "carry_vs_pull", {"m": 15, "d": 2},
      "Carrying a load across level ground vs pulling it up over a pulley (Exercise 5.5 d).", c=["zero-work"]),
    P("ws-p1", r"In the {{fig-carry.carry|first picture}} the man holds the load up with an {{fig-carry.carry-force|upward force}} while "
               r"walking {{fig-carry.carry-displacement|horizontally}}: the angle is $90^\circ$, so he does **no work against gravity**. "
               r"In the {{fig-carry.pull|second}}, the rope lifts {{fig-carry.load-rise|the load through a height}} equal to the distance "
               r"walked, so the work is $mgd$.", c=["zero-work"]),
    T("ws-t2", [r"Angle $\theta$ between $\mathbf{F}$ and $\mathbf{d}$", r"$\cos\theta$", "Work", "Example"], [
        [r"$0^\circ \le \theta < 90^\circ$", "+", "**positive**: the force helps the motion", "Gravity on a falling ball; a horse pulling a cart"],
        [r"$90^\circ$", "0", "**zero**", "Normal force on a block sliding along a horizontal floor"],
        [r"$90^\circ < \theta \le 180^\circ$", "−", "**negative**: the force opposes the motion", r"Friction on a sliding block ($\theta = 180^\circ$, $\cos 180^\circ = -1$)"],
    ], title="Positive, zero and negative work", quick=r"$\theta < 90^\circ$: $W > 0$; $\theta = 90^\circ$: $W = 0$; $\theta > 90^\circ$: $W < 0$.", c=["work-sign"]),
    HOOK("ws-hook", "**Helps, ignores, fights**: a force that *helps* the motion does positive work, one *at right angles ignores* it (zero), one that *fights* it does negative work."),
    TRAP("ws-tr1", r"Work can be **negative**, but it is still a **scalar**: the minus sign says the force takes energy away, not that "
                   r"the work points backwards.", quick="Negative work is a scalar with a minus sign, not a direction.", c=["work-sign"]),
    CHK("ws-chk", [
        ("The work done by friction on a block sliding along a floor is:", ["positive", "zero", "negative", "positive or negative depending on speed"], 2,
         r"Friction acts opposite to the displacement: $\theta = 180^\circ$, $\cos\theta = -1$."),
        ("A satellite moves in a circular orbit. The work done by gravity in one small displacement is zero because:",
         ["gravity is zero in space", "the force is perpendicular to the displacement", "the satellite has no mass", "the displacement is zero"], 1,
         r"Gravity points to the centre; the displacement is along the tangent: $\theta = 90^\circ$."),
    ]),
]

units = [
    T("wu-t1", ["Quantity", "Formula", "Dimensions", "SI unit"], [
        ["Work", r"$W = \mathbf{F}\cdot\mathbf{d}$", r"$[ML^2T^{-2}]$", "joule (J) = N m"],
        ["Energy", r"e.g. $K = \tfrac{1}{2}mv^2$", r"$[ML^2T^{-2}]$", "joule (J)"],
    ], title="Work and energy share dimensions and unit",
       caption="The joule is named after James Prescott Joule (1811–1869).", quick=r"Work and energy: $[ML^2T^{-2}]$, joule (J).", c=["work-units"]),
    T("wu-t2", ["Unit", "Value in joules"], [
        ["erg", r"$10^{-7}$ J"], ["electron volt (eV)", r"$1.6\times10^{-19}$ J"], ["calorie (cal)", "4.186 J"],
        ["kilowatt hour (kWh)", r"$3.6\times10^{6}$ J"],
    ], title="Table 5.1 Other units of work and energy", quick=r"erg $= 10^{-7}$ J; eV $= 1.6\times10^{-19}$ J; cal $= 4.186$ J; kWh $= 3.6\times10^{6}$ J.",
       c=["work-units"]),
    TRAP("wu-tr1", r"The **kilowatt hour is a unit of energy**, not of power: $1\,\text{kWh} = 1000\,\text{W} \times 3600\,\text{s} = 3.6\times10^6$ J.",
         quick="kWh = energy (3.6 MJ), not power.", c=["work-units"]),
    CHK("wu-chk", [
        ("The dimensional formula of work is:", [r"$[MLT^{-2}]$", r"$[ML^2T^{-2}]$", r"$[ML^2T^{-3}]$", r"$[MT^{-2}]$"], 1, r"Force $\times$ distance: $[MLT^{-2}][L] = [ML^2T^{-2}]$."),
        ("1 kWh equals:", ["1000 J", "3600 J", r"$3.6\times10^{6}$ J", r"$3.6\times10^{3}$ J"], 2, r"$1000$ W $\times$ $3600$ s $= 3.6\times10^{6}$ J."),
    ]),
]

pairs = [
    P("wp-p1", r"Newton's third law makes the **forces** of an action-reaction pair equal and opposite. Their **works need not be**, "
               r"because the two bodies can have **different displacements**.", c=["pair-work"]),
    EX("wp-ex1", r"**Example 5.3** A cyclist skids to a stop in 10 m. The road's force on the cycle is 200 N, directly opposite to the "
                 r"motion. (a) How much work does the road do on the cycle? (b) How much work does the cycle do on the road?", [
        r"(a) The stopping force and the displacement are at $180^\circ$: $W_r = Fd\cos\theta = 200\times10\times\cos\pi = -2000$ J.",
        "This negative work removes the cycle's kinetic energy and brings it to rest (WE theorem).",
        r"(b) By Newton's third law the cycle pushes the road with 200 N, but the **road does not move**: $d = 0$, so the work is **zero**.",
    ], c=["pair-work"]),
    L("wp-l1", [
        r"Forces: $\mathbf{F}_{12} + \mathbf{F}_{21} = 0$ **always** (third law).",
        r"Works: $W_{12} + W_{21} \neq 0$ **in general**; it may be zero in particular cases.",
        "Reason: work depends on each body's own displacement.",
    ], title="Action-reaction: forces cancel, works need not", quick=r"$\mathbf{F}_{12} + \mathbf{F}_{21} = 0$ always; $W_{12} + W_{21} \neq 0$ in general.", c=["pair-work"]),
    CHK("wp-chk", [
        ("In Example 5.3, the work done by the cycle on the road is zero because:",
         ["the forces are unequal", "the road has no displacement", "friction does no work", "the cycle stops"], 1,
         r"$W = Fd\cos\theta$ with $d = 0$ for the road."),
        ("For an action-reaction pair of forces, which is always true?",
         ["their works add to zero", "their works are equal", "the forces add to zero", "both do positive work"], 2,
         "Only the forces are always equal and opposite; the works depend on the displacements."),
    ]),
]

work_concepts = {
    "work-formula": con("wk-d1", "Work by a constant force", "W = F d cos θ = F·d."),
    "work-components": con("wk-p1", "Only the parallel component works", "F cos θ does the work; F sin θ does none."),
    "zero-work": con("ws-t1", "Zero work", "d = 0, F = 0 or F ⟂ d."),
    "work-sign": con("ws-t2", "Sign of work", "θ < 90° positive, 90° zero, > 90° negative."),
    "work-units": con("wu-t1", "Units of work", "[ML²T⁻²], joule; erg, eV, cal, kWh."),
    "pair-work": con("wp-l1", "Work in action-reaction pairs", "Forces cancel; works need not."),
}

NOTE_53 = note("5.3", "49e097a5-569e-4dcc-8593-49910061f30d", "Work", [
    sub("work-formula", "92575e09-c8b3-4807-a6be-6a4f6ee01b4d", "Definition and formula of work (W = F·d)", formula),
    sub("work-sign", "6729f985-a646-4a34-848f-70877daf001e", "Zero, positive and negative work", signs),
    sub("work-units", "7bbd8c57-8d8f-415a-9297-53ccf17583df", "Units and dimensions of work", units),
    sub("action-reaction-work", "aa6d1aee-159c-45ec-a41a-59ad507c090c", "Work in action-reaction pairs", pairs),
], work_concepts, [
    r"$W = (F\cos\theta)d = \mathbf{F}\cdot\mathbf{d}$: only the force's component along the displacement does work.",
    r"Zero work: no displacement, no force, or force ⟂ displacement ($\cos 90^\circ = 0$).",
    r"Sign: $\theta < 90^\circ$ positive (helps), $90^\circ$ zero, $\theta > 90^\circ$ negative (friction, $\cos 180^\circ = -1$).",
    r"Work and energy: $[ML^2T^{-2}]$, joule; 1 kWh $= 3.6\times10^6$ J (energy, not power).",
    r"Action-reaction forces cancel, but their works need not: the road does $-2000$ J on the cycle, the cycle does 0 on the road.",
    "Carrying a load across level ground does no work against gravity; lifting it through d does mgd.",
])
