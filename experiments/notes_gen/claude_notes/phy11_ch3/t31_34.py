from build import *

# ============================================================== 3.1 Introduction
why = [
    P("in-p1", r"In Chapter 2 an object moved along **one straight line**. There, direction needed nothing more than a sign: "
               r"$+$ for one way, $-$ for the other. In a **plane** (two dimensions) or in **space** (three), an object can head "
               r"in infinitely many directions, and a sign can no longer say which one. We need a quantity that carries a "
               r"**size and a direction together**: a ==vector==.", c=["why-vectors"]),
    T("in-t1", ["", "Motion along a line (Ch 2)", "Motion in a plane (Ch 3)"], [
        ["Directions possible", "two: forward or backward", "any direction in the plane"],
        ["How direction is shown", r"a sign, $+$ or $-$", r"a **vector**: an arrow, or components such as $x\hat{i} + y\hat{j}$"],
        ["Position", r"one number, $x$", r"two numbers, $(x, y)$, or the vector $\mathbf{r}$"],
        ["Velocity and acceleration", "along the same line", "can point in different directions (any angle between them)"],
    ], title="From one dimension to two", quick="1D: a sign is enough. 2D/3D: direction needs vectors.", c=["why-vectors"]),
    L("in-l1", [
        "**The language of vectors**: what a vector is, multiplying it by a number, adding and subtracting (by drawing and by components).",
        "**Describing motion with vectors**: position, displacement, velocity and acceleration in a plane.",
        "**Constant acceleration in a plane**: two independent one-dimensional motions at once.",
        "**Projectile motion**: a thrown ball, the most important example of the above.",
        "**Uniform circular motion**: constant speed, yet accelerated, because the direction keeps changing. Circular motion is "
        "everywhere in daily life: wheels, fans, a stone on a string, satellites.",
    ], style="number", title="What this chapter builds, in order", c=["chapter-map"]),
    TIP("in-tip", "Everything in this chapter works the same way in three dimensions: add a $z$-component. The book stays in a plane "
                  "because two components are enough to show every idea."),
    CHK("in-chk", [
        ("Why is a + or − sign enough to show direction in Chapter 2 but not here?",
         ["signs only work for scalars", "along a line there are only two directions; in a plane there are infinitely many",
          "velocity has no direction along a line", "motion in a plane has no acceleration"], 1,
         "A line allows only forward and backward; a plane allows every direction, so a full vector is needed."),
        ("Which of these motions needs vectors to describe it fully?",
         ["a lift going up and down a shaft", "a car on a straight road", "a football kicked across a field", "a stone dropped from rest"], 2,
         "The football moves both forward and up/down at once: its motion is in a plane."),
    ]),
]

intro_concepts = {
    "why-vectors": con("in-t1", "Why vectors?", "In a plane, direction cannot be shown by a sign: it needs a vector."),
    "chapter-map": con("in-l1", "Plan of the chapter", "Vector algebra → motion in a plane → constant acceleration → projectiles → circular motion."),
}

NOTE_31 = note("3.1", "2a49887b-8902-4fc4-ae04-8b8979336113", "Introduction", [
    sub("why-vectors", "f1ca19b2-658b-4c5f-829f-35ab96b6b718", "Why motion in a plane needs vectors", why),
], intro_concepts, [
    "Along a line, direction is a sign (+ or −); in a plane or in space it needs a vector.",
    "A vector carries a size and a direction together.",
    "The chapter first builds vector algebra, then uses it for motion.",
    "Motion with constant acceleration in a plane splits into two independent 1D motions.",
    "Projectiles and uniform circular motion are the two key applications.",
])

# ============================================================== 3.2 Scalars and vectors
sv = [
    D("sv-d1", "Scalar", r"A quantity with **magnitude only**, fully given by **one number and a unit**. Scalars combine by "
      r"ordinary arithmetic. *Examples:* distance, mass, temperature, time, volume, density, speed.",
      quick="Scalar: magnitude only (number + unit); ordinary arithmetic.", c=["scalar"]),
    D("sv-d2", "Vector", r"A quantity with **magnitude and direction** that **adds by the triangle law** (equivalently, the "
      r"parallelogram law). *Examples:* displacement, velocity, acceleration, force.",
      quick="Vector: magnitude + direction + obeys the triangle (parallelogram) law of addition.", c=["vector"]),
    TRAP("sv-tr1", r"Having a direction is **not enough** to be a vector: the quantity must also **add like a vector**. Electric "
                   r"current flows in a direction along a wire, yet currents meeting at a junction simply add as numbers, so "
                   r"current is a **scalar**.", quick="Direction alone does not make a vector; it must obey vector addition.",
         c=["vector"]),
    T("sv-t1", ["Scalars", "Vectors"], [
        ["distance, path length", "displacement"],
        ["speed", "velocity"],
        ["mass, time, temperature", "acceleration, force"],
        ["volume, density, energy, work, power", "momentum, impulse"],
        ["pressure, electric current, charge", "angular velocity, angular momentum"],
    ], title="Common examples", quick="Scalar–vector pairs: distance/displacement, speed/velocity.", c=["scalar", "vector"]),
    L("sv-l1", [
        r"**In print:** a bold letter, $\mathbf{v}$, $\mathbf{A}$, $\mathbf{r}$.",
        r"**By hand:** an arrow over the letter, $\vec{v}$, since bold is hard to write.",
        r"**Magnitude** (the size, also called the absolute value): $|\mathbf{v}| = v$, written in light (normal) type.",
    ], title="How vectors are written", quick=r"Vector: bold $\mathbf{v}$ or $\vec{v}$; its magnitude: $|\mathbf{v}| = v$.", c=["notation"]),
    P("sv-p1", r"Scalars follow ordinary arithmetic, with one rule: you can only **add or subtract** quantities with the **same "
               r"unit** (2 kg + 3 kg makes sense; 2 kg + 3 s does not). **Multiplying and dividing** scalars of different units is "
               r"fine: mass ÷ volume gives density. *Examples from the book:* a rectangle 1.0 m × 0.5 m has perimeter "
               r"$1.0 + 0.5 + 1.0 + 0.5 = 3.0$ m (a scalar); a day's maximum and minimum temperatures 35.6 °C and 24.2 °C differ "
               r"by 11.4 °C; an aluminium cube of side 10 cm and mass 2.7 kg has volume $10^{-3}$ m$^3$ and density "
               r"$2.7 \times 10^3$ kg m$^{-3}$, all scalars.", c=["scalar"]),
    EX("sv-ex1", r"Classify as scalar or vector: volume, speed, acceleration, number of moles, velocity, displacement. "
                 r"(Based on Exercise 3.1)", [
        r"**Scalars:** volume, speed, number of moles (a number and a unit, no direction).",
        r"**Vectors:** acceleration, velocity, displacement (each has a direction and adds by the triangle law).",
    ], c=["scalar", "vector"]),
    CHK("sv-chk", [
        ("Which of these is a vector?", ["speed", "time", "displacement", "temperature"], 2,
         "Displacement has a direction and adds by the triangle law."),
        ("Electric current has a direction, yet it is a scalar because:",
         ["it has no unit", "it does not obey the law of vector addition", "it is always positive", "it cannot be measured"], 1,
         "A vector must add by the triangle law; currents at a junction simply add as numbers."),
        ("Which pair is a scalar and its matching vector?", ["mass and weight", "distance and displacement", "speed and acceleration", "time and velocity"], 1,
         "Distance is the scalar path length; displacement is the vector from start to finish."),
    ]),
]

posdisp = [
    P("pd-p1", r"To describe where an object is in a plane, first fix a reference point, the **origin O**. Then every position "
               r"is an arrow from O.", c=["position-vector"]),
    D("pd-d1", "Position vector", r"The vector from the origin O to the object's position P: {{@fig-3-1/a:r|$\mathbf{r} = \mathbf{OP}$}}. Its length is "
      r"the distance of P from O; its direction is the direction in which P lies as seen from O.", r"\mathbf{r} = \mathbf{OP}",
      quick=r"Position vector $\mathbf{r} = \mathbf{OP}$: from the origin to the object.", c=["position-vector"]),
    D("pd-d2", "Displacement vector", r"If the object moves from P (at time $t$) to P′ (at time $t'$), the vector {{@fig-3-1/a:vector-3|$\mathbf{PP'}$}}, with its "
      r"tail at P and its tip at P′, is the displacement. It is the **straight line from the initial to the final position**.",
      r"\mathbf{PP'} = \mathbf{r'} - \mathbf{r}",
      quick=r"Displacement = straight arrow from start to finish, $\mathbf{r'} - \mathbf{r}$.", c=["displacement"]),
    BF("phy11-03-fig-3-1", r"(a) Position vectors {{@fig-3-1/a:r|$\mathbf{r}$}} and {{@fig-3-1/a:r′|$\mathbf{r'}$}} and "
       r"{{@fig-3-1/a:vector-3|the displacement from P to P′}}. (b) {{@fig-3-1/b:curve-1|Three different journeys}} from P to Q "
       r"(PABCQ, PDQ, PBEFQ), {{@fig-3-1/b:vector-1|one displacement $\mathbf{PQ}$}}. Press Play to draw it step by step.",
       c=["displacement"]),
    P("pd-p2", r"The displacement **depends only on the end points**, not on the route. In Fig. 3.1(b), {{@fig-3-1/b:curve-2|the three journeys}} have "
               r"different lengths but {{@fig-3-1/b:vector-1|the same displacement $\mathbf{PQ}$}}. Because a straight line is the shortest route between "
               r"two points, ==the magnitude of displacement is never more than the path length==.", c=["displacement"]),
    FX("pd-fx", "Displacement and path length", r"|\text{displacement}| \le \text{path length}",
       quick=r"$|\text{displacement}| \le$ path length; equal only for straight-line motion without turning back.",
       note="The two are equal only when the object moves along a straight line and never reverses.", c=["displacement"]),
    EX("pd-ex1", r"A cyclist goes from the centre O of a circular park (radius 1 km) to the edge at P, rides a quarter of the "
                 r"circumference to Q, and returns to O. Find the displacement and the path length. (Exercise 3.9, Fig. 3.20)", [
        r"He ends where he started (O), so the **displacement is zero**.",
        r"Path length = {{@fig-3-20:curve-1|OP}} + {{@fig-3-20:curve-2|arc PQ}} + {{@fig-3-20:curve-3|QO}} "
        r"$= 1 + \tfrac{1}{4}(2\pi \times 1) + 1 = 2 + \tfrac{\pi}{2} \approx 3.57$ km.",
        r"Zero displacement with a non-zero path length is common: it happens on **every** round trip.",
    ], c=["displacement"]),
    BF("phy11-03-fig-3-20", r"The cyclist's round trip O → P → Q → O: the path length is 3.57 km but the displacement is zero.", c=["displacement"]),
    TRAP("pd-tr1", r"\"Displacement\" is not \"distance travelled\". After a full lap of a track, the distance is the whole lap but the "
                   r"displacement is **zero**.", quick="Round trip: displacement 0, distance not 0.", c=["displacement"]),
    CHK("pd-chk", [
        ("A runner completes exactly one lap of a 400 m circular track. Her displacement is:", ["400 m", "200 m", "zero", "127 m"], 2,
         "She ends where she started, so the displacement is zero."),
        ("When is the magnitude of displacement equal to the path length?",
         ["always", "never", "only for motion along a straight line without turning back", "only for circular motion"], 2,
         "Any turn or reversal makes the path longer than the straight line between the ends."),
    ], explain=("Explain why the magnitude of displacement can never exceed the distance travelled.", [
        "Displacement is the straight line joining the initial and final positions",
        "The distance travelled is the length of the actual path",
        "A straight line is the shortest path between two points",
        "So every other path is at least as long; equality only for straight-line motion without reversal"])),
]

equal = [
    D("eq-d1", "Equal vectors", r"Two vectors {{@fig-3-2/a:A|$\mathbf{A}$}} and {{@fig-3-2/a:B|$\mathbf{B}$}} are equal, $\mathbf{A} = \mathbf{B}$, **if and only if** they "
      r"have the **same magnitude and the same direction**.", quick=r"$\mathbf{A} = \mathbf{B}$: same magnitude **and** same direction.",
      c=["equality"]),
    BF("phy11-03-fig-3-2", r"(a) {{@fig-3-2/a:A|$\mathbf{A}$}} and {{@fig-3-2/a:B|$\mathbf{B}$}}: slide $\mathbf{B}$ parallel to itself onto "
       r"$\mathbf{A}$ and the two coincide, so they are equal. (b) {{@fig-3-2/b:A′|$\mathbf{A'}$}} and {{@fig-3-2/b:B′|$\mathbf{B'}$}} have the same length but different directions: not equal.", c=["equality"]),
    L("eq-l1", [
        r"**The test:** slide one vector parallel to itself until the two tails meet. If the tips also meet, the vectors are equal.",
        r"**Free vectors:** in this chapter a vector has no fixed place; moving it parallel to itself does not change it. That is "
        r"why the sliding test works.",
        r"**Localised vectors:** some vectors do depend on where they act (a force on a door: pushing at the hinge or at the edge "
        r"is not the same). These appear later, in rotation (Chapter 6).",
    ], title="Testing equality", quick="Slide parallel, tails together: equal if the tips meet too.", c=["equality"]),
    TRAP("eq-tr1", r"Same length is **not** enough: two vectors of equal magnitude pointing in different directions, like "
                   r"{{@fig-3-2/b:A′|$\mathbf{A'}$}} and {{@fig-3-2/b:B′|$\mathbf{B'}$}}, are **unequal**.",
         quick="Equal magnitudes alone do not make equal vectors.", c=["equality"]),
    CHK("eq-chk", [
        (r"$\mathbf{P} = a\hat{i} + 5\hat{j}$ and $\mathbf{Q} = b\hat{i} + 5\hat{j}$ are equal vectors. Then:", [r"$a = b$", r"$a = 5b$", r"$b = 5a$", "cannot be decided"], 0,
         "Equal vectors have equal components, so a = b."),
        ("Two cars move at 60 km/h, one due north and one due east. Their velocities are:",
         ["equal, since the speeds are equal", "unequal, since the directions differ", "equal and opposite", "both zero"], 1,
         "Equal vectors need the same magnitude and the same direction."),
    ]),
]

concepts_32 = {
    "scalar": con("sv-d1", "Scalar", "Magnitude only; ordinary arithmetic; same units to add."),
    "vector": con("sv-d2", "Vector", "Magnitude + direction + obeys the triangle law."),
    "notation": con("sv-l1", "Writing vectors", "Bold or arrow for the vector; |v| = v for its magnitude."),
    "position-vector": con("pd-d1", "Position vector", "r = OP, from the origin to the object."),
    "displacement": con("pd-d2", "Displacement", "Straight line from start to finish; |displacement| ≤ path length."),
    "equality": con("eq-d1", "Equal vectors", "Same magnitude and same direction; free vectors can slide parallel."),
}

NOTE_32 = note("3.2", "9f0f9b37-25e2-4bd5-b2fb-31720d2cc95c", "Scalars and vectors", [
    sub("scalars-vectors", "878818df-6f78-4ced-83bc-20e294b5d4a4", "Scalars and vectors", sv),
    sub("position-displacement", "78ebfb3a-eb0a-4710-85fc-d2e85a53ccb4", "Position and displacement vectors", posdisp),
    sub("equality", "c7c89f5a-c454-4638-b718-fdb6a8b7c25c", "Equality of vectors", equal),
], concepts_32, [
    "Scalar: magnitude only. Vector: magnitude + direction + adds by the triangle law.",
    "Current has a direction but is a scalar: it does not add like a vector.",
    r"Position vector $\mathbf{r} = \mathbf{OP}$; displacement is the straight arrow from start to finish.",
    r"Displacement depends only on the end points; $|\text{displacement}| \le$ path length.",
    "Equal vectors: same magnitude and same direction.",
    "Free vectors may be slid parallel to themselves without changing.",
])

# ============================================================== 3.3 Multiplication by a real number
mult = [
    P("mu-p1", r"Multiplying a vector by an ordinary number (a **scalar** $\lambda$) stretches or shrinks it, and a negative number "
               r"also **reverses** it. The result is always a vector **along the same line** as the original.", c=["scalar-multiple"]),
    T("mu-t1", [r"The number $\lambda$", r"Magnitude of $\lambda\mathbf{A}$", r"Direction of $\lambda\mathbf{A}$"], [
        [r"$\lambda > 0$ (e.g. 2)", r"$\lambda A$ ({{@fig-3-3/a:2A|$2\mathbf{A}$ is twice as long}})", r"same as {{@fig-3-3/a:A|$\mathbf{A}$}}"],
        [r"$\lambda < 0$ (e.g. −1.5)", r"$|\lambda| A$ ({{@fig-3-3/b:−1.5A|$-1.5\mathbf{A}$ is 1.5 times as long}})", r"**opposite** to {{@fig-3-3/b:A|$\mathbf{A}$}}"],
        [r"$\lambda = -1$", r"$A$", r"opposite: this is {{@fig-3-3/b:−A|$-\mathbf{A}$}}"],
        [r"$\lambda = 0$", "0", r"none: the null vector $\mathbf{0}$"],
    ], title=r"What multiplying by $\lambda$ does", quick=r"$|\lambda\mathbf{A}| = |\lambda| A$; direction kept if $\lambda > 0$, reversed if $\lambda < 0$.",
       c=["scalar-multiple"]),
    BF("phy11-03-fig-3-3", r"(a) {{@fig-3-3/a:A|$\mathbf{A}$}} and {{@fig-3-3/a:2A|$2\mathbf{A}$}}: same direction, twice as long. "
       r"(b) {{@fig-3-3/b:−A|$-\mathbf{A}$}} and {{@fig-3-3/b:−1.5A|$-1.5\mathbf{A}$}}: "
       r"multiplying by a negative number reverses the direction.", c=["scalar-multiple"]),
    P("mu-p2", r"The number can carry its own **unit**. Then the product has a new physical meaning, with dimensions multiplied: "
               r"a constant velocity vector times a time gives a **displacement** vector, $\mathbf{d} = \mathbf{v}\,t$. Mass times "
               r"velocity gives momentum, $\mathbf{p} = m\mathbf{v}$, which points along $\mathbf{v}$ because $m > 0$.", c=["dimension"]),
    EX("mu-ex1", r"$\mathbf{A}$ has magnitude 2.7 units due east. Find $4\mathbf{A}$ and $-\tfrac{1}{3}\mathbf{A}$.", [
        r"$4\mathbf{A}$: magnitude $4 \times 2.7 = 10.8$ units, direction **due east** (4 > 0).",
        r"$-\tfrac{1}{3}\mathbf{A}$: magnitude $\tfrac{1}{3}\times 2.7 = 0.9$ unit, direction **due west** (negative number).",
    ], c=["scalar-multiple"]),
    CHK("mu-chk", [
        (r"$\mathbf{A}$ is 3 units due north. $-2\mathbf{A}$ is:", ["6 units due north", "6 units due south", "3 units due south", "−6 units due north"], 1,
         "Magnitude |−2| × 3 = 6; the negative sign reverses the direction."),
        (r"A velocity of $5\hat{i}$ m/s multiplied by a time of 3 s gives:", [r"a velocity $15\hat{i}$ m/s", r"a displacement $15\hat{i}$ m",
          r"an acceleration $15\hat{i}$ m/s$^2$", "a scalar 15 m"], 1, "Velocity × time has the dimension of length: a displacement along the velocity."),
    ]),
]

concepts_33 = {
    "scalar-multiple": con("mu-t1", "Multiplying by a number", "|λA| = |λ|A; λ > 0 keeps the direction, λ < 0 reverses it."),
    "dimension": con("mu-p2", "Numbers with units", "Velocity × time = displacement; mass × velocity = momentum."),
}

NOTE_33 = note("3.3", "d8c2275f-2c35-4dbb-ae98-75e1cdb8214f", "Multiplication of vectors by real numbers", [
    sub("multiplication", "6b6fb587-c1d5-4ad9-a722-1d5423f1a074", "Multiplying a vector by a real number", mult),
], concepts_33, [
    r"$\lambda\mathbf{A}$ is a vector along the same line as $\mathbf{A}$, of magnitude $|\lambda|A$.",
    r"$\lambda > 0$ keeps the direction; $\lambda < 0$ reverses it.",
    r"$-\mathbf{A}$ has the same magnitude as $\mathbf{A}$ and the opposite direction.",
    r"$0 \cdot \mathbf{A}$ is the null vector.",
    r"If $\lambda$ has a unit, the product is a new quantity: $\mathbf{v}t$ is a displacement.",
])

# ============================================================== 3.4 Addition and subtraction: graphical method
graph = [
    P("ga-p1", r"Vectors are drawn as arrows whose **lengths are proportional to their magnitudes** (a chosen scale) and whose "
               r"directions are their directions. Adding them is then a matter of geometry.", c=["triangle-law"]),
    D("ga-d1", "Triangle (head-to-tail) law", r"To add {{@extra-triangle-law:B|$\mathbf{B}$}} to {{@extra-triangle-law:A|$\mathbf{A}$}}, place the "
      r"**tail of $\mathbf{B}$ at the head of $\mathbf{A}$**. The sum {{@extra-triangle-law:R|$\mathbf{R} = \mathbf{A} + \mathbf{B}$}} is the "
      r"arrow from the **tail of $\mathbf{A}$ to the head of $\mathbf{B}$**. The three arrows form a triangle.", quick=r"Head to tail; $\mathbf{R}$ = from the first tail to the last head.",
      c=["triangle-law"]),
    BF("phy11-03-extra-triangle-law", r"Press Play: {{@extra-triangle-law:B|$\mathbf{B}$}} slides, without turning, until its tail sits on "
       r"the head of {{@extra-triangle-law:A|$\mathbf{A}$}}; then {{@extra-triangle-law:R|$\mathbf{R}$}} closes the triangle.", c=["triangle-law"]),
    BF("phy11-03-fig-3-4", r"(a) {{@fig-3-4/a:A|$\mathbf{A}$}} and {{@fig-3-4/a:B|$\mathbf{B}$}}. (b) {{@fig-3-4/b:R = A + B|$\mathbf{A} + \mathbf{B}$}} "
       r"head to tail. (c) {{@fig-3-4/c:R = B + A|$\mathbf{B} + \mathbf{A}$}} gives the same $\mathbf{R}$. (d) Adding three vectors in either "
       r"grouping gives {{@fig-3-4/d:(A + B) + C|the same result}}.", c=["laws"]),
    D("ga-d2", "Parallelogram law", r"Place {{@extra-parallelogram-law:A|$\mathbf{A}$}} and {{@extra-parallelogram-law:B|$\mathbf{B}$}} **tail to tail** at O "
      r"and {{@extra-parallelogram-law:construction|complete the parallelogram}}. The sum {{@extra-parallelogram-law:R|$\mathbf{R}$}} "
      r"is the **diagonal from O**. It gives exactly the same $\mathbf{R}$ as the triangle law: the two laws are "
      r"equivalent.", quick=r"Tails together; $\mathbf{R}$ = diagonal of the parallelogram from the common tail.", c=["parallelogram-law"]),
    BF("phy11-03-extra-parallelogram-law", r"Tails together at O: {{@extra-parallelogram-law:R|$\mathbf{R}$}} is the diagonal of "
       r"{{@extra-parallelogram-law:construction|the parallelogram}}, the same vector the "
       r"triangle law gives (the upper half of the parallelogram *is* the triangle).", c=["parallelogram-law"]),
    BF("phy11-03-fig-3-6", r"(a) Tails brought to a common origin O. (b) The parallelogram OQSP and its diagonal "
       r"{{@fig-3-6/b:R|$\mathbf{R}$}}. (c) The triangle law gives {{@fig-3-6/c:R|the same $\mathbf{R}$}}.", c=["parallelogram-law"]),
    T("ga-t1", ["Law", "Statement", "Meaning"], [
        ["Commutative", r"$\mathbf{A} + \mathbf{B} = \mathbf{B} + \mathbf{A}$", r"the order of adding does not matter: "
         r"{{@fig-3-4/b:R = A + B|Fig. 3.4(b)}} and {{@fig-3-4/c:R = B + A|(c)}} give the same $\mathbf{R}$"],
        ["Associative", r"$(\mathbf{A} + \mathbf{B}) + \mathbf{C} = \mathbf{A} + (\mathbf{B} + \mathbf{C})$", r"the grouping does not "
         r"matter: {{@fig-3-4/d:(A + B) + C|Fig. 3.4(d)}}"],
    ], title="Two laws of vector addition (Eqs. 3.1, 3.2)", quick=r"$\mathbf{A} + \mathbf{B} = \mathbf{B} + \mathbf{A}$; $(\mathbf{A}+\mathbf{B})+\mathbf{C} = \mathbf{A}+(\mathbf{B}+\mathbf{C})$.",
       c=["laws"]),
    D("ga-d3", "Subtraction", r"Subtracting $\mathbf{B}$ means **adding its negative**: $\mathbf{A} - \mathbf{B} = \mathbf{A} + (-\mathbf{B})$. "
      r"Reverse {{@extra-subtraction:B|$\mathbf{B}$}}, then add it head to tail to {{@extra-subtraction:A|$\mathbf{A}$}}; "
      r"{{@extra-subtraction:R|the arrow that closes the triangle}} is $\mathbf{A} - \mathbf{B}$.", r"\mathbf{A} - \mathbf{B} = \mathbf{A} + (-\mathbf{B})",
      quick=r"$\mathbf{A} - \mathbf{B} = \mathbf{A} + (-\mathbf{B})$: reverse $\mathbf{B}$, then add.", c=["subtraction"]),
    BF("phy11-03-extra-subtraction", r"Press Play: {{@extra-subtraction:B|$\mathbf{B}$}} turns right round into $-\mathbf{B}$, slides to the "
       r"head of {{@extra-subtraction:A|$\mathbf{A}$}}, and {{@extra-subtraction:R|$\mathbf{R} = \mathbf{A} - \mathbf{B}$}} closes the triangle.", c=["subtraction"]),
    BF("phy11-03-fig-3-5", r"(a) {{@fig-3-5/a:A|$\mathbf{A}$}}, {{@fig-3-5/a:B|$\mathbf{B}$}} and {{@fig-3-5/a:−B|$-\mathbf{B}$}}. "
       r"(b) {{@fig-3-5/b:R_2 = A − B|$\mathbf{R_2} = \mathbf{A} - \mathbf{B}$}}, with "
       r"{{@fig-3-5/b:R_1 = A + B|$\mathbf{R_1} = \mathbf{A} + \mathbf{B}$}} shown for comparison: in a parallelogram the two diagonals are the sum and the difference.",
       c=["subtraction"]),
    TIP("ga-tip1", r"In the parallelogram of $\mathbf{A}$ and $\mathbf{B}$, **one diagonal is** {{@fig-3-5/b:R_1 = A + B|$\mathbf{A} + \mathbf{B}$}} "
                   r"**and the other is** {{@fig-3-5/b:R_2 = A − B|$\mathbf{A} - \mathbf{B}$}} (from the head of $\mathbf{B}$ to the head of $\mathbf{A}$)."),
    TRAP("ga-tr1", r"The angle between two vectors is measured with them **tail to tail**. If they are drawn head to tail, first slide one "
                   r"so the tails meet; otherwise you get $180^\circ - \theta$ instead of $\theta$.",
         quick="Measure the angle between vectors with the tails together.", c=["triangle-law"]),
    EX("ga-ex1", r"**Example 3.1** Rain falls vertically at 35 m s$^{-1}$. A wind starts blowing from east to west at 12 m s$^{-1}$. In which "
                 r"direction should a boy at a bus stop hold his umbrella?", [
        r"The drops now have two velocities at once: {{@fig-3-7:v_r|$\mathbf{v_r}$}} (down, 35 m/s) and {{@fig-3-7:v_w|$\mathbf{v_w}$}} "
        r"(westward, 12 m/s). Their resultant is {{@fig-3-7:R|$\mathbf{R} = \mathbf{v_r} + \mathbf{v_w}$}}.",
        r"They are perpendicular, so $R = \sqrt{35^2 + 12^2} = 37$ m s$^{-1}$.",
        r"Angle with the vertical: $\tan\theta = \dfrac{v_w}{v_r} = \dfrac{12}{35} = 0.343$, so $\theta \approx 19^\circ$.",
        r"The rain arrives slanting towards the west, so the umbrella should be tilted about $19^\circ$ from the vertical "
        r"**towards the east** (into the oncoming rain).",
    ], c=["triangle-law"]),
    BF("phy11-03-fig-3-7", r"Rain ({{@fig-3-7:v_r|$\mathbf{v_r}$}}) and wind ({{@fig-3-7:v_w|$\mathbf{v_w}$}}) add to {{@fig-3-7:R|$\mathbf{R}$}}, at $\theta \approx 19^\circ$ to the vertical.",
       c=["triangle-law"]),
    CHK("ga-chk", [
        ("In the head-to-tail method, the resultant goes from:",
         ["the head of the first vector to the tail of the last", "the tail of the first vector to the head of the last",
          "the head of the last vector to the tail of the first", "the midpoint of the first to the midpoint of the last"], 1,
         "Place the vectors head to tail; R joins the first tail to the last head."),
        (r"In the parallelogram formed by $\mathbf{A}$ and $\mathbf{B}$ drawn from a common point, the two diagonals represent:",
         [r"$\mathbf{A} + \mathbf{B}$ and $\mathbf{A} - \mathbf{B}$", r"$\mathbf{A}$ and $\mathbf{B}$", r"$2\mathbf{A}$ and $2\mathbf{B}$", r"$\mathbf{A} + \mathbf{B}$ only"], 0,
         "One diagonal is the sum, the other the difference."),
        (r"$\mathbf{A} - \mathbf{B}$ is the same as:", [r"$\mathbf{B} - \mathbf{A}$", r"$\mathbf{A} + (-\mathbf{B})$", r"$-\mathbf{A} + \mathbf{B}$", r"$-(\mathbf{A} + \mathbf{B})$"], 1,
         "Subtracting a vector means adding its negative."),
    ], explain=("Explain, with a sketch in words, why the triangle law and the parallelogram law give the same resultant.", [
        "In the parallelogram, the side opposite to B is parallel and equal to B",
        "So it is the same free vector as B, placed with its tail at the head of A",
        "The diagonal from O therefore joins the tail of A to the head of that copy of B",
        "That is exactly the triangle-law resultant: the two laws are equivalent"])),
]

zero = [
    D("zv-d1", "Null (zero) vector", r"A vector of **zero magnitude**, written $\mathbf{0}$. Since its magnitude is zero, **no direction** "
      r"can be given to it. It appears when equal and opposite vectors are added: $\mathbf{A} + (-\mathbf{A}) = \mathbf{0}$.",
      r"\mathbf{A} - \mathbf{A} = \mathbf{0},\quad |\mathbf{0}| = 0", quick=r"$\mathbf{0}$: zero magnitude, no definite direction; $\mathbf{A} - \mathbf{A} = \mathbf{0}$.",
      c=["null-vector"]),
    T("zv-t1", ["Property", "In words"], [
        [r"$\mathbf{A} + \mathbf{0} = \mathbf{A}$", "adding the null vector changes nothing"],
        [r"$\lambda\,\mathbf{0} = \mathbf{0}$", "any multiple of the null vector is still null"],
        [r"$0\,\mathbf{A} = \mathbf{0}$", "any vector times the number zero is the null vector"],
    ], title="Properties of the null vector (Eq. 3.4)", quick=r"$\mathbf{A} + \mathbf{0} = \mathbf{A}$, $\lambda\mathbf{0} = \mathbf{0}$, $0\mathbf{A} = \mathbf{0}$.",
       c=["null-vector"]),
    P("zv-p1", r"**Physical meaning.** An object goes from P to P′ and comes back to P. Its start and end coincide, so its "
               r"**displacement is the null vector**, even though it travelled a distance. In the same way, forces that balance "
               r"each other add up to $\mathbf{0}$.", c=["null-vector"]),
    TRAP("zv-tr1", r"Write the null vector in bold, $\mathbf{0}$, in vector equations: $\mathbf{A} + (-\mathbf{A}) = \mathbf{0}$, not the "
                   r"number 0. A vector can never equal a scalar.", quick=r"A vector sum is $\mathbf{0}$ (the null vector), not the number 0.",
         c=["null-vector"]),
    CHK("zv-chk", [
        ("The resultant of two vectors of equal magnitude pointing in opposite directions is:",
         ["twice either vector", "the null vector", "perpendicular to both", "undefined"], 1, "Equal and opposite vectors cancel: A + (−A) = 0."),
        ("A person walks 3 km east, then 3 km west. The displacement is:", ["6 km east", "6 km", "zero (the null vector)", "3 km west"], 2,
         "Back at the start: the displacement is the null vector."),
    ]),
]

concepts_34 = {
    "triangle-law": con("ga-d1", "Triangle law", "Head to tail; R joins the first tail to the last head."),
    "parallelogram-law": con("ga-d2", "Parallelogram law", "Tails together; R is the diagonal; same as the triangle law."),
    "laws": con("ga-t1", "Commutative and associative", "Order and grouping do not change a vector sum."),
    "subtraction": con("ga-d3", "Subtraction", "A − B = A + (−B)."),
    "null-vector": con("zv-d1", "Null vector", "Zero magnitude, no direction; A − A = 0."),
}

NOTE_34 = note("3.4", "0df0f8e9-5561-460d-8ea8-3a870d04c514", "Addition and subtraction of vectors — graphical method", [
    sub("graphical-addition", "d28a1be5-a6a1-432d-944a-ebc19df3e4dc", "Adding and subtracting vectors by drawing", graph),
    sub("null-vector", "cf7c8195-1430-4c3c-8420-498fc0a0ed85", "The null (zero) vector", zero),
], concepts_34, [
    "Triangle law: head to tail; the resultant joins the first tail to the last head.",
    "Parallelogram law: tails together; the resultant is the diagonal. Both laws agree.",
    r"Addition is commutative and associative.",
    r"$\mathbf{A} - \mathbf{B} = \mathbf{A} + (-\mathbf{B})$; the parallelogram's other diagonal.",
    r"Null vector: zero magnitude, no direction; $\mathbf{A} + \mathbf{0} = \mathbf{A}$.",
    "Measure the angle between two vectors with their tails together.",
])
