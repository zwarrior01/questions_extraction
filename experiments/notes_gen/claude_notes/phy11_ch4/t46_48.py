from build import *

# ============================================================== 4.6 Newton's third law
third = [
    P("tl-p1", r"The second law relates the force on a body to its acceleration. But where does the force come from? In Newtonian "
               r"mechanics, ==a force on a body always comes from some other body==, and the second body is pushed back. You feel a "
               r"compressed spring push your hand. The Earth pulls a stone down, and the stone pulls the Earth up just as hard; we do not "
               r"notice, because the Earth is so massive that the same force barely changes its motion.", c=["pairs"]),
    D("tl-d1", "Newton's third law of motion", r"*To every action, there is always an equal and opposite reaction.* Plainly: ==forces always "
      r"occur in pairs; the force on body A by B is equal and opposite to the force on B by A==.",
      r"\mathbf{F}_{AB} = -\mathbf{F}_{BA}", quick=r"$\mathbf{F}_{AB} = -\mathbf{F}_{BA}$: forces come in equal and opposite pairs, on two different bodies.",
      c=["third-law"]),
    P("tl-p2", r"Newton's wording is so crisp that it has entered everyday language, and for the same reason misconceptions about it abound. "
               r"The points below clear them up.",
      c=["third-law"]),
    L("tl-l1", [
        r"**\"Action\" and \"reaction\" just mean force.** Say \"force on A by B\" and \"force on B by A\" and the confusion disappears.",
        r"**No cause and effect.** Neither force comes first; they act at the same instant, and either may be called the action.",
        r"**They act on different bodies.** When you study the motion of A, only $\mathbf{F}_{AB}$ acts on it. Adding $\mathbf{F}_{AB}$ and "
        r"$\mathbf{F}_{BA}$ to claim \"the net force is zero\" is an error.",
        r"**Inside a system they cancel.** For the system (A + B) as a whole, $\mathbf{F}_{AB}$ and $\mathbf{F}_{BA}$ are internal and add to "
        r"$\mathbf{0}$. That is why the second law works for whole bodies and systems of particles.",
    ], style="number", title="Four points that prevent most mistakes", quick="Action = reaction in size; simultaneous; on different bodies; cancel only inside a system.",
       c=["third-law-points"]),
    TRAP("tl-tr1", r"A book's weight and the table's normal force on it are equal and opposite, but they are **not** an action–reaction pair: "
                   r"both act on the **same** body (the book), and they are of different kinds. The partner of the book's weight is the "
                   r"book's pull on the **Earth**; the partner of the table's push on the book is the book's push on the **table**.",
         quick="Equal and opposite forces on the same body are never an action–reaction pair.", c=["third-law-points"]),
    BF("phy11-04-fig-4-6", r"Two identical balls hit a rigid wall at the same speed $u$ and rebound with it: (a) {{@fig-4-6/a:in|head-on}}, (b) "
       r"{{@fig-4-6/b:in|at $30^\circ$ to}} {{@fig-4-6/b:normal|the normal}}. In both, the force on the ball, and so on the wall, is along the normal.",
       c=["wall-example"]),
    EX("tl-ex1", r"**Example 4.5** Two identical billiard balls strike a rigid wall with the same speed $u$, one head-on and one at $30^\circ$ "
                 r"to the normal, and rebound without change of speed (Fig. 4.6). (i) What is the direction of the force on the wall due to "
                 r"each ball? (ii) What is the ratio of the impulses on the balls?", [
        r"Work out the impulse **on the ball** (second law), then use the third law for the wall. Take $x$ along the normal, out of the wall.",
        r"(a) Head-on: {{@fig-4-6/a:in|$p_x$ before}} $= -mu$ (towards the wall), {{@fig-4-6/a:out|after}} $= +mu$; $p_y = 0$ throughout. "
        r"Impulse: $x$-part $2mu$, $y$-part 0.",
        r"(b) At $30^\circ$: {{@fig-4-6/b:in|before}} $p_x = -mu\cos 30^\circ$, $p_y = mu\sin 30^\circ$; {{@fig-4-6/b:out|after}} $p_x = +mu\cos 30^\circ$, "
        r"$p_y = mu\sin 30^\circ$. Only $p_x$ reverses, so the impulse is $2mu\cos 30^\circ$ along $x$ and zero along $y$.",
        r"So in **both** cases the force on the ball is along {{@fig-4-6/b:normal|the normal}}, out of the wall, and by the third law the force on "
        r"the wall is along the normal, **into** the wall, not at $30^\circ$. Its size cannot be found, since the collision time is not given.",
        r"Ratio of impulses: $\dfrac{2mu}{2mu\cos 30^\circ} = \dfrac{2}{\sqrt{3}} \approx 1.2$.",
    ], c=["wall-example"]),
    TOP("tl-top", "If action and reaction are equal and opposite, why don't they cancel, so that nothing could ever move?",
        "Because the reaction is a little smaller than the action.",
        r"They are exactly equal, but they act on **different bodies**. A body's motion depends only on the forces **on it**. When a horse "
        r"pulls a cart, the cart pulls the horse back equally, but the cart moves because of the forces on the cart alone (the horse's pull "
        r"versus friction on the cart).",
        "The topper insists on equality and points to the different bodies.", c=["third-law-points"]),
    CHK("tl-chk", [
        ("Action and reaction forces:", ["act on the same body and cancel", "act on different bodies and never cancel each other's effect on those bodies",
          "differ in size if the masses differ", "act one after the other"], 1, "They are simultaneous, equal, opposite and on different bodies."),
        ("A book rests on a table. The reaction to the Earth's pull on the book is:", ["the table's upward push on the book",
          "the book's pull on the Earth", "the book's push on the table", "the table's weight"], 1, "The pair of 'Earth on book' is 'book on Earth'."),
        ("A ball hits a smooth wall at 30° to the normal and rebounds at the same speed. The force on the wall is:", ["at 30° to the wall",
          "along the wall", "along the normal, into the wall", "zero"], 2, "Only the normal component of momentum changes."),
    ], explain=("Why does the stone's pull on the Earth produce no noticeable effect, though it equals the Earth's pull on the stone?", [
        "By the third law the two forces are equal in magnitude",
        "Acceleration = force ÷ mass for each body (second law)",
        "The Earth's mass is enormous compared with the stone's",
        "So the Earth's acceleration is negligibly small, while the stone's is g"])),
]

concepts_46 = {
    "pairs": con("tl-p1", "Forces come from bodies", "A force on a body always comes from another body."),
    "third-law": con("tl-d1", "Third law", "F_AB = −F_BA."),
    "third-law-points": con("tl-l1", "Using the third law", "Simultaneous; different bodies; cancel only inside a system."),
    "wall-example": con("tl-ex1", "Ball and wall", "Force on the wall is along the normal; impulse ratio 2/√3."),
}

NOTE_46 = note("4.6", "386f9ffc-3b0e-4877-85d5-4a6299fa06d6", "Newton’s third law of motion", [
    sub("third-law", "309ea4c6-51bf-4474-a186-0275b6895a27", "Newton's third law of motion", third),
], concepts_46, [
    r"Forces always come in pairs: $\mathbf{F}_{AB} = -\mathbf{F}_{BA}$.",
    "Action and reaction are simply two forces; they are simultaneous, with no cause and effect.",
    "They act on different bodies, so they never cancel each other's effect on those bodies.",
    "Within a system they are internal and add to zero.",
    "Weight and normal force on a book are not an action–reaction pair (same body).",
    "Ball rebounding from a wall: the force on the wall is along the normal.",
])

# ============================================================== 4.7 Conservation of momentum
conserve = [
    P("cm-p1", r"The second and third laws together give one of the most important results in physics. Take a bullet fired from a gun.",
      c=["recoil"]),
    DER("cm-der1", "Recoil of a gun", r"gun and bullet at rest; force $\mathbf{F}$ on the bullet by the gun for a time $\Delta t$",
        [(r"\text{force on gun by bullet} = -\mathbf{F}", "third law"),
         (r"\Delta\mathbf{p}_b = \mathbf{F}\,\Delta t,\quad \Delta\mathbf{p}_g = -\mathbf{F}\,\Delta t", "second law, same time interval for both"),
         (r"\mathbf{p}_b = \mathbf{F}\,\Delta t,\quad \mathbf{p}_g = -\mathbf{F}\,\Delta t", "both start at rest, so change = final momentum")],
        r"\mathbf{p}_b + \mathbf{p}_g = \mathbf{0}", quick=r"Recoil: $\mathbf{p}_g = -\mathbf{p}_b$; total momentum stays zero.", c=["recoil"]),
    BF("phy11-04-extra-recoil", r"Before firing the total momentum is zero; after, {{@extra-recoil:bullet|the bullet}} and {{@extra-recoil:gun|the gun}} "
       r"carry {{@extra-recoil:momenta|equal and opposite momenta}}, so the light bullet flies fast and the heavy gun recoils slowly.", c=["recoil"]),
    D("cm-d1", "Law of conservation of momentum", r"==The total momentum of an isolated system of interacting particles is conserved.== "
      r"An **isolated** system is one with no net external force. Internal forces change the momenta of individual particles, but they come in "
      r"equal and opposite pairs, so their changes cancel.", quick="Isolated system (no net external force): total momentum constant.",
      c=["conservation"]),
    DER("cm-der2", "Collision of two bodies", r"bodies A and B with momenta $\mathbf{p}_A$, $\mathbf{p}_B$ before and $\mathbf{p}'_A$, $\mathbf{p}'_B$ after",
        [(r"\mathbf{F}_{AB}\,\Delta t = \mathbf{p}'_A - \mathbf{p}_A", "second law for A, during the contact time"),
         (r"\mathbf{F}_{BA}\,\Delta t = \mathbf{p}'_B - \mathbf{p}_B", "second law for B, same time"),
         (r"\mathbf{F}_{AB} = -\mathbf{F}_{BA} \;\Rightarrow\; \mathbf{p}'_A - \mathbf{p}_A = -(\mathbf{p}'_B - \mathbf{p}_B)", "third law")],
        r"\mathbf{p}'_A + \mathbf{p}'_B = \mathbf{p}_A + \mathbf{p}_B", quick=r"$\mathbf{p}'_A + \mathbf{p}'_B = \mathbf{p}_A + \mathbf{p}_B$ (Eq. 4.9).",
        c=["collision"]),
    P("cm-p2", r"This holds for **every** collision, elastic or inelastic. In an **elastic** collision there is a second condition: the total "
               r"kinetic energy is also unchanged (Chapter 5).", c=["collision"]),
    EX("cm-ex1", r"A gun of mass 4 kg fires a 50 g bullet at 300 m s$^{-1}$. Find the recoil speed of the gun.", [
        r"Total momentum before firing is zero, so after firing $m v_b + M V = 0$.",
        r"$V = -\dfrac{m v_b}{M} = -\dfrac{0.05 \times 300}{4} = -3.75$ m s$^{-1}$: the gun moves back at 3.75 m s$^{-1}$.",
    ], c=["recoil"]),
    TRAP("cm-tr1", r"Momentum is conserved only when the **net external** force on the system is zero. It is a **vector** law: conserve each "
                   r"component separately, with signs.", quick="Conserve vector momentum only for zero net external force; component by component.",
         c=["conservation"]),
    CHK("cm-chk", [
        ("The law of conservation of momentum follows from:", ["the first law alone", "the second and third laws", "the law of gravitation", "energy conservation"], 1,
         "Second law for each body plus equal and opposite internal forces (third law)."),
        ("In an inelastic collision of two bodies (no external force):", ["neither momentum nor kinetic energy is conserved",
          "total momentum is conserved but kinetic energy is not", "kinetic energy is conserved but momentum is not", "both are conserved"], 1,
         "Momentum is conserved in every collision; kinetic energy only in elastic ones."),
    ], explain=("Show how the law of conservation of momentum follows from Newton's second and third laws for two colliding bodies.", [
        r"During contact, A gets impulse $\mathbf{F}_{AB}\Delta t$ = change in A's momentum; B gets $\mathbf{F}_{BA}\Delta t$ = change in B's momentum",
        r"By the third law $\mathbf{F}_{AB} = -\mathbf{F}_{BA}$, acting for the same time",
        "So the change in A's momentum is equal and opposite to the change in B's",
        "Adding, the total momentum after equals the total momentum before"])),
]

concepts_47 = {
    "recoil": con("cm-der1", "Recoil", "p_gun = −p_bullet; total stays zero."),
    "conservation": con("cm-d1", "Conservation of momentum", "Isolated system: total momentum constant."),
    "collision": con("cm-der2", "Collisions", "p′A + p′B = pA + pB, elastic or not."),
}

NOTE_47 = note("4.7", "7136b1a1-ac26-4ab1-8f47-c3fee3e57849", "Conservation of momentum", [
    sub("conservation", "949916eb-029d-43b6-b961-a6f34bb8578a", "The law of conservation of momentum", conserve),
], concepts_47, [
    "Second law + third law ⇒ conservation of momentum.",
    r"Gun and bullet: $\mathbf{p}_g = -\mathbf{p}_b$; the gun recoils.",
    "The total momentum of an isolated system (no net external force) is conserved.",
    r"Collisions: $\mathbf{p}'_A + \mathbf{p}'_B = \mathbf{p}_A + \mathbf{p}_B$, elastic or inelastic.",
    "In elastic collisions kinetic energy is conserved as well.",
    "It is a vector law: conserve each component separately.",
])

# ============================================================== 4.8 Equilibrium of a particle
eqm = [
    D("eq-d1", "Equilibrium of a particle", r"The state in which the **net external force on the particle is zero**. By the first law the "
      r"particle is then at rest or in uniform motion.", r"\sum \mathbf{F} = \mathbf{0}", quick=r"Equilibrium: $\sum\mathbf{F} = \mathbf{0}$ (rest or uniform motion).",
      c=["equilibrium"]),
    BF("phy11-04-fig-4-7", r"(a) Two forces in equilibrium: {{@fig-4-7/a:F_1|$\mathbf{F_1}$}} and {{@fig-4-7/a:F_2|$\mathbf{F_2}$}} are equal and "
       r"opposite. (b) With three forces, {{@fig-4-7/b:F_3|$\mathbf{F_3}$}} is equal and opposite to {{@fig-4-7/b:vector-3|the resultant of "
       r"$\mathbf{F_1}$ and $\mathbf{F_2}$}}. (c) {{@fig-4-7/c:F_3|The three forces}} placed head to tail close a triangle.", c=["three-forces"]),
    T("eq-t1", ["Number of forces", "Condition for equilibrium", "Picture"], [
        ["two", r"$\mathbf{F_1} = -\mathbf{F_2}$ (Eq. 4.10)", r"{{@fig-4-7/a:F_2|equal and opposite}}"],
        ["three (concurrent)", r"$\mathbf{F_1} + \mathbf{F_2} + \mathbf{F_3} = \mathbf{0}$ (Eq. 4.11)",
         r"any one is {{@fig-4-7/b:vector-3|equal and opposite to the resultant of the other two}}; head to tail they {{@fig-4-7/c:F_1|close a triangle}}"],
        ["$n$ forces", r"$\mathbf{F_1} + \mathbf{F_2} + \dots + \mathbf{F_n} = \mathbf{0}$", "head to tail they close an $n$-sided polygon"],
    ], title="Equilibrium under concurrent forces", quick="Forces in equilibrium, drawn head to tail, form a closed polygon.", c=["three-forces"]),
    FX("eq-fx", "Equilibrium in components", r"\sum F_x = 0,\qquad \sum F_y = 0,\qquad \sum F_z = 0",
       quick=r"Equilibrium: $\sum F_x = 0$, $\sum F_y = 0$, $\sum F_z = 0$ (Eq. 4.12).",
       note="The vector condition is three ordinary equations, one per axis: this is how it is used in calculations.", c=["components"]),
    TRAP("eq-tr1", r"For an extended **body**, zero net force is not enough: there must also be zero net **torque** (rotational equilibrium), "
                   r"as you will see in Chapter 6. For a particle, zero net force is all.", quick="Body: zero force and zero torque; particle: zero force.",
         c=["equilibrium"]),
    CHK("eq-chk", [
        ("A particle is in equilibrium under forces of 6 N and 8 N at right angles and a third force F. F is:", ["2 N", "10 N", "14 N", "zero"], 1,
         r"F balances the resultant $\sqrt{36 + 64} = 10$ N."),
        ("Three forces acting on a particle in equilibrium, drawn head to tail, form:", ["a straight line", "a closed triangle", "an open triangle", "a circle"], 1,
         "Their vector sum is zero."),
    ]),
]

fbd = [
    D("fb-d1", "Free-body diagram", r"A diagram of **one chosen body** (or point) on its own, showing **every force on it** from other bodies, "
      r"and no forces that it exerts on others.", quick="Free-body diagram: one body, all the forces on it, nothing else.", c=["free-body"]),
    BF("phy11-04-fig-4-8", r"(a) A 6 kg mass on a 2 m rope with {{@fig-4-8/a:pull|a 50 N horizontal pull}} at the mid-point P. (b) Free-body "
       r"diagram of the mass: {{@fig-4-8/b:force-t-2|$T_2$}} up, {{@fig-4-8/b:force-60-n|60 N}} down. (c) Free-body diagram of P: "
       r"{{@fig-4-8/c:force-t-1|$T_1$}}, {{@fig-4-8/c:force-t-2|$T_2$}} and {{@fig-4-8/c:force-50-n|50 N}}.", c=["free-body"]),
    EX("fb-ex1", r"**Example 4.6** A 6 kg mass hangs from the ceiling by a 2 m rope. A horizontal force of 50 N is applied at the mid-point P "
                 r"of the rope. Find the angle the upper rope makes with the vertical in equilibrium ($g = 10$ m s$^{-2}$; rope massless).", [
        r"**The mass** ({{@fig-4-8/b:body|free-body diagram (b)}}): {{@fig-4-8/b:force-t-2|$T_2$}} balances {{@fig-4-8/b:force-60-n|its weight}}, "
        r"so $T_2 = 6 \times 10 = 60$ N.",
        r"**The point P** ({{@fig-4-8/c:body|diagram (c)}}): three forces, {{@fig-4-8/c:force-t-1|$T_1$}} at angle $\theta$ to the vertical, "
        r"{{@fig-4-8/c:force-t-2|$T_2 = 60$ N}} down and {{@fig-4-8/c:force-50-n|50 N}} sideways. Horizontal and vertical parts must each vanish:",
        r"$T_1\cos\theta = T_2 = 60$ N and $T_1\sin\theta = 50$ N.",
        r"Divide: $\tan\theta = \dfrac{5}{6}$, so $\theta = \tan^{-1}\dfrac{5}{6} \approx 40^\circ$.",
        "The answer depends neither on the rope's length nor on where along it the horizontal force acts.",
    ], c=["free-body"]),
    L("fb-l1", [
        "Choose the body (or point) whose equilibrium you want.",
        "Draw it alone and mark every force on it: weight, tensions, normal forces, applied forces.",
        "Choose perpendicular axes and resolve each force into components.",
        r"Set $\sum F_x = 0$ and $\sum F_y = 0$ and solve.",
        "If one body is not enough (more unknowns than equations), draw another body's free-body diagram.",
    ], style="number", title="Solving an equilibrium problem", quick="Pick body → all forces on it → components → ΣFx = 0, ΣFy = 0.", c=["free-body"]),
    TIP("fb-tip", r"A massless string has the **same tension along its length**, and pulls along itself, away from the body it is tied to. "
                  r"So {{@fig-4-8/b:force-t-2|$T_2$}} on the mass and {{@fig-4-8/c:force-t-2|$T_2$}} on P are the same 60 N."),
    CHK("fb-chk", [
        ("A free-body diagram of a body shows:", ["all forces it exerts on other bodies", "all forces acting on it, only",
          "all forces in the system", "only the external forces it exerts"], 1, "Only the forces on the chosen body."),
        ("In Example 4.6 the tension in the lower part of the rope is:", ["50 N", "60 N", "78 N", "10 N"], 1, "It supports the 6 kg mass: 60 N."),
    ]),
]

concepts_48 = {
    "equilibrium": con("eq-d1", "Equilibrium of a particle", "Net force zero."),
    "three-forces": con("eq-t1", "Concurrent forces", "Head to tail they close a polygon."),
    "components": con("eq-fx", "In components", "ΣFx = ΣFy = ΣFz = 0."),
    "free-body": con("fb-d1", "Free-body diagram", "One body, all forces on it."),
}

NOTE_48 = note("4.8", "84be4e2c-b6fb-41ae-82f2-31ac3164b531", "Equilibrium of a particle", [
    sub("condition", "b194e929-95f1-4ab2-a5ea-22f078ef36a2", "Condition for equilibrium of a particle", eqm),
    sub("free-body-example", "b0020022-1d36-42cc-932a-64b2bfaf5b41", "Free-body diagrams and an equilibrium example", fbd),
], concepts_48, [
    r"A particle is in equilibrium when $\sum\mathbf{F} = \mathbf{0}$: at rest or in uniform motion.",
    r"Two forces: equal and opposite. Three: each balances the resultant of the other two.",
    "Forces in equilibrium, drawn head to tail, close a polygon.",
    r"In components: $\sum F_x = \sum F_y = \sum F_z = 0$.",
    "Free-body diagram: one body, every force on it.",
    r"Example 4.6: $T_2 = 60$ N, $\tan\theta = 5/6$, $\theta \approx 40^\circ$.",
])
