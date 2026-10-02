from build import *

# ============================================================== 4.5 Newton's second law
momentum = [
    P("mo-p1", r"The first law covers the case of **zero** net force. The second law handles the general case: how a net force changes "
               r"motion. The key quantity turns out to be **momentum**.", c=["momentum"]),
    D("mo-d1", "Momentum", r"The product of a body's mass and velocity: $\mathbf{p} = m\mathbf{v}$. It is a **vector**, in the direction "
      r"of the velocity; SI unit kg m s$^{-1}$ (= N s).", r"\mathbf{p} = m\mathbf{v}",
      quick=r"$\mathbf{p} = m\mathbf{v}$; vector along $\mathbf{v}$; unit kg m s$^{-1}$.", c=["momentum"]),
    T("mo-t1", ["Everyday observation", "What it shows"], [
        ["Pushing a loaded truck to a given speed needs far more force than pushing a small car to it in the same time", "**mass** matters"],
        ["A heavy falling stone is harder to catch than a light one", "**mass** matters"],
        ["A fast bullet pierces tissue; the same bullet slowly does little harm", "**speed** matters"],
        [r"A cricketer draws his hands back while catching", "the **time** over which momentum changes matters"],
        [r"The same force for the same time gives a heavy and a light body the **same momentum** (the light one goes faster)", "force × time fixes the change in **momentum**"],
        [r"Whirling a stone on a string at constant speed still needs a force", "changing the **direction** of momentum needs force too"],
    ], title="Why momentum is the right quantity (the book's observations)", quick="Mass, speed and the time of change all matter: the effect of a force is a rate of change of momentum.",
       c=["momentum-evidence"]),
    BF("phy11-04-fig-4-3", r"The same change of momentum $mu$ for the ball. {{@fig-4-3:still|Hands held still}}: it stops in a very short time, "
       r"so the force is large. {{@fig-4-3:drawn-back|Hands drawn back}}: the stopping time is longer and the force smaller, as "
       r"{{@fig-4-3:graph|the force–time graph}} shows.", c=["momentum-evidence"]),
    BF("phy11-04-fig-4-4", r"A stone whirled at constant speed: {{@fig-4-4:v|its velocity, and so its momentum,}} keeps turning, so a force is "
       r"needed: {{@fig-4-4:a|the pull of the string towards the centre}}. A faster stone or a smaller circle needs a bigger pull.",
       c=["momentum-direction"]),
    TRAP("mo-tr1", r"Momentum changes when **either** its size **or** its direction changes. A stone moving in a circle at constant speed has "
                   r"constant $|\mathbf{p}|$ but a changing $\mathbf{p}$, so a force acts on it.", quick="Changing direction = changing momentum = force needed.",
         c=["momentum-direction"]),
    CHK("mo-chk", [
        (r"A 0.5 kg particle moves with velocity $(6\hat{i} + 8\hat{j})$ m/s. The magnitude of its momentum is:", ["5 kg m/s", "7 kg m/s", "10 kg m/s", "14 kg m/s"], 0,
         r"$v = \sqrt{36 + 64} = 10$ m/s, so $p = 0.5 \times 10 = 5$ kg m/s."),
        ("A constant force acts for the same time on two bodies at rest, of masses m and 4m. After that time:", ["the lighter body has more momentum",
          "both have the same momentum", "the heavier body has more momentum", "both have the same speed"], 1,
         "Same force for the same time gives the same change in momentum."),
    ]),
]

second = [
    D("sl-d1", "Newton's second law of motion", r"*The rate of change of momentum of a body is directly proportional to the applied force "
      r"and takes place in the direction in which the force acts.*", quick=r"$\mathbf{F} \propto d\mathbf{p}/dt$, in the direction of the force.",
      c=["second-law"]),
    DER("sl-der", r"From the statement to $\mathbf{F} = m\mathbf{a}$", r"a force $\mathbf{F}$ acts for $\Delta t$; momentum changes by $\Delta\mathbf{p} = m\,\Delta\mathbf{v}$",
        [(r"\mathbf{F} \propto \frac{\Delta\mathbf{p}}{\Delta t} \;\Rightarrow\; \mathbf{F} = k\,\frac{\Delta\mathbf{p}}{\Delta t}", "the law as a proportion, k a constant"),
         (r"\mathbf{F} = k\,\frac{d\mathbf{p}}{dt}", r"take the limit $\Delta t \to 0$ (Eq. 4.2)"),
         (r"\frac{d\mathbf{p}}{dt} = \frac{d}{dt}(m\mathbf{v}) = m\frac{d\mathbf{v}}{dt} = m\mathbf{a}", "for a body of fixed mass (Eq. 4.3)"),
         (r"\mathbf{F} = k\,m\mathbf{a}", "Eq. 4.4"),
         (r"k = 1", "the unit of force is chosen so that k is 1")],
        r"\mathbf{F} = \frac{d\mathbf{p}}{dt} = m\mathbf{a}", quick=r"$\mathbf{F} = d\mathbf{p}/dt = m\mathbf{a}$ (fixed mass).", c=["second-law"]),
    D("sl-d2", "Newton (unit of force)", r"The force that gives a mass of 1 kg an acceleration of 1 m s$^{-2}$: 1 N = 1 kg m s$^{-2}$. "
      r"(Dimensions: [M L T$^{-2}$].)", r"1\ \text{N} = 1\ \text{kg m s}^{-2}", quick=r"1 N = 1 kg m s$^{-2}$.", c=["newton"]),
    L("sl-l1", [
        r"**Consistent with the first law:** $\mathbf{F} = \mathbf{0}$ gives $\mathbf{a} = \mathbf{0}$.",
        r"**A vector law:** it is three equations, $F_x = dp_x/dt = ma_x$, $F_y = ma_y$, $F_z = ma_z$ (Eq. 4.6). A force changes only the "
        r"velocity component **along** itself; the component perpendicular to it is unchanged (a projectile's horizontal velocity).",
        r"**For a system too:** for a rigid body or a system of particles, $\mathbf{F}$ is the **total external** force and $\mathbf{a}$ "
        r"the acceleration of its centre of mass (Chapter 6). Internal forces are not included.",
        r"**A local law:** the force **here and now** sets the acceleration **here and now**; a body carries no memory of earlier forces.",
    ], style="number", title="Four points about the second law", quick="Agrees with law 1; vector (3 component equations); external force only; local in time and place.",
       c=["second-law-points"]),
    BF("phy11-04-extra-train-drop-two-views", r"A stone dropped from an accelerating train, on one clock. {{@extra-train-drop-two-views:ground-view|From "
       r"the ground}}: once let go it keeps the horizontal speed it had and only falls. {{@extra-train-drop-two-views:train-view|From the train}}: "
       r"it seems to drift back, because the train speeds up under it. The stone has no horizontal force, so no horizontal acceleration.",
       c=["second-law-points"]),
    BF("phy11-04-fig-4-5", r"Fig. 4.5: the moment after release, {{@fig-4-5:path|the stone}} has no horizontal force or acceleration (air "
       r"resistance neglected). It carries no memory of {{@fig-4-5:train|the train's}} acceleration.", c=["second-law-points"]),
    BF("phy11-04-extra-push-block", r"Net force, not any single force, gives the acceleration: {{@extra-push-block:force-f|10 N push}} minus "
       r"{{@extra-push-block:force-f-k|4 N friction}} leaves {{@extra-push-block:net|6 N net}}, so $a = 6/2 = 3$ m s$^{-2}$.", c=["net-force"]),
    TRAP("sl-tr1", r"In $\mathbf{F} = m\mathbf{a}$, $\mathbf{F}$ is the **net external force**. $m\mathbf{a}$ is the **effect** of the force, "
                   r"not another force to be added to the others.", quick=r"$m\mathbf{a}$ is not a force; $\mathbf{F}$ is the net external force.",
         c=["net-force"]),
    L("sl-l2", [
        r"**Force need not be along the velocity.** It can be along $\mathbf{v}$, against it, perpendicular to it or at any angle; it is "
        r"**always along the acceleration**.",
        r"**Zero velocity does not mean zero force.** At the top of a vertical throw $\mathbf{v} = \mathbf{0}$, yet the force is still $mg$ "
        r"and the acceleration $g$.",
    ], title="Two common misconceptions", quick="F ∥ a always, not necessarily ∥ v; v = 0 does not imply F = 0.", c=["net-force"]),
    EX("sl-ex1", r"**Example 4.2** A bullet of mass 0.04 kg moving at 90 m s$^{-1}$ enters a heavy wooden block and stops after 60 cm. What "
                 r"is the average resistive force on it?", [
        r"Treat the retardation as constant: $v^2 = u^2 + 2as$ with $v = 0$ gives $a = -\dfrac{u^2}{2s} = -\dfrac{90 \times 90}{2 \times 0.6} = -6750$ m s$^{-2}$.",
        r"Second law: $F = ma = 0.04 \times 6750 = 270$ N, opposing the motion.",
        "The real force need not be constant, so this is the **average** resistive force.",
    ], c=["second-law"]),
    EX("sl-ex2", r"**Example 4.3** A particle of mass $m$ moves as $y = ut + \tfrac{1}{2}gt^2$. Find the force on it.", [
        r"$v = \dfrac{dy}{dt} = u + gt$, and $a = \dfrac{dv}{dt} = g$.",
        r"$F = ma = mg$: the particle is moving under gravity, with $y$ measured along $\mathbf{g}$.",
    ], c=["second-law"]),
    TIP("sl-tip", r"When momentum is given as a function of time, differentiate it: $\mathbf{F} = d\mathbf{p}/dt$. When position is given, "
                  r"differentiate twice to get $\mathbf{a}$, then multiply by $m$."),
    CHK("sl-chk", [
        (r"A 2 kg body has acceleration 3 m s$^{-2}$ under a net force of:", ["1.5 N", "5 N", "6 N", "9 N"], 2, r"$F = ma = 2 \times 3 = 6$ N."),
        (r"The moment after a stone is dropped from a train accelerating at 1 m/s$^2$, its horizontal acceleration (no air resistance) is:",
         [r"1 m/s$^2$ forward", r"1 m/s$^2$ backward", "zero", "$g$"], 2, "No horizontal force acts once it is released: the second law is local."),
        ("At the highest point of a ball thrown straight up, the net force on the ball is:", ["zero", "its weight mg, downward", "upward", "mg/2"], 1,
         "v = 0 for an instant, but gravity still acts: a = g."),
    ], explain=("Explain why the force on a stone just released from an accelerating train has no horizontal part.", [
        "The second law is local: the force at an instant fixes the acceleration at that instant",
        "Once released, the stone is not in contact with the train; only gravity acts on it (air neglected)",
        "Gravity is vertical, so there is no horizontal force and no horizontal acceleration",
        "The stone keeps the horizontal velocity it had at release; it does not remember the train's acceleration"])),
]

impulse = [
    D("im-d1", "Impulse", r"The product of a force and the time for which it acts, equal to the **change in momentum** it produces: "
      r"impulse $= \mathbf{F}\,\Delta t = \Delta\mathbf{p}$. A vector, along the force; unit N s (= kg m s$^{-1}$).",
      r"\text{Impulse} = \mathbf{F}\,\Delta t = \Delta\mathbf{p} = \mathbf{p}_f - \mathbf{p}_i",
      quick=r"Impulse $= \mathbf{F}\Delta t = \Delta\mathbf{p}$; unit N s.", c=["impulse"]),
    D("im-d2", "Impulsive force", r"A **large** force acting for a **very short** time to produce a finite change in momentum: a bat hitting a "
      r"ball, a ball bouncing off a wall. Historically such forces were put in a separate category; in Newtonian mechanics it is an "
      r"ordinary force, just large and brief.",
      quick="Impulsive force: large, brief, but an ordinary force.", c=["impulse"]),
    P("im-p1", r"Why the idea is useful: in a collision the force and the contact time are each hard to measure, but their product, the "
               r"change in momentum, is easy to find from the velocities before and after.", c=["impulse"]),
    F("fig-impulse-area", "graph", {"x": {"label": "t", "min": 0, "max": 5}, "y": {"label": "F", "min": 0, "max": 6},
                                     "items": [{"id": "curve", "type": "curve", "fn": "5*exp(-(x-2)*(x-2))", "color": "v", "label": "impulsive F"},
                                               {"id": "area", "type": "area", "fn": "5*exp(-(x-2)*(x-2))", "from": 0, "to": 4, "color": "pos"}]},
      r"A real impulsive force rises and falls quickly ({{fig-impulse-area.curve|the curve}}). {{fig-impulse-area.area|The area under it}} is "
      r"the impulse, the change in momentum, even when the force itself is not constant.", c=["impulse-area"]),
    P("im-p2", r"For a force that varies, impulse is {{fig-impulse-area.area|the area under the force–time graph}}; for a constant force this "
               r"is just $F\,\Delta t$. The same impulse can be a big force for a short time or a small force for a long time: this is why "
               r"{{@fig-4-3:drawn-back|drawing the hands back}} makes a catch painless.", c=["impulse-area"]),
    EX("im-ex1", r"**Example 4.4** A batsman hits a 0.15 kg ball straight back to the bowler without changing its speed of 12 m s$^{-1}$. "
                 r"Find the impulse on the ball.", [
        r"Take the direction from the batsman towards the bowler as positive. Before: $p_i = -0.15 \times 12 = -1.8$ kg m s$^{-1}$. After: $p_f = +1.8$ kg m s$^{-1}$.",
        r"Impulse $= p_f - p_i = 1.8 - (-1.8) = 3.6$ N s, from the batsman towards the bowler.",
        "The bat's force and the contact time are unknown, yet the impulse is easy to find.",
    ], c=["impulse"]),
    TRAP("im-tr1", r"When a ball reverses direction, the change in momentum is $mu - (-mu) = 2mu$, **not** zero. Subtract the vectors, with signs.",
         quick=r"Rebound: $\Delta p = 2mu$, not 0.", c=["impulse"]),
    CHK("im-chk", [
        (r"A 0.60 kg block at rest is pushed by a constant 12 N force for 0.25 s on a smooth floor. The impulse is:", ["3 N s", "0.25 N s", "48 N s", "7.2 N s"], 0,
         r"Impulse $= F\Delta t = 12 \times 0.25 = 3$ N s."),
        (r"A 0.2 kg ball moving at 10 m/s along $+x$ rebounds from a wall at 8 m/s along $-x$. The magnitude of the impulse on it is:",
         ["0.4 N s", "2 N s", "3.6 N s", "1.6 N s"], 2, r"$\Delta p = 0.2(-8) - 0.2(10) = -3.6$ N s."),
        ("A fielder draws his hands back while catching a fast ball because this:", ["reduces the change in momentum",
          "increases the time of stopping, reducing the force", "increases the impulse", "reduces the ball's mass"], 1,
         "The impulse (change in momentum) is fixed; a longer time means a smaller force."),
    ], explain=("Using impulse, explain why a fielder lowers his hands while catching a cricket ball.", [
        "The ball must be brought from speed u to rest, so its change in momentum mu is fixed",
        "Impulse = force × time = change in momentum",
        "Moving the hands back increases the time over which the ball stops",
        "So the same impulse is delivered by a smaller force, which does not hurt"])),
]

concepts_45 = {
    "momentum": con("mo-d1", "Momentum", "p = m v, a vector along v."),
    "momentum-evidence": con("mo-t1", "Why momentum", "Mass, speed and time of change all matter."),
    "momentum-direction": con("mo-tr1", "Direction counts", "A change in direction is a change in momentum."),
    "second-law": con("sl-der", "Second law", "F = dp/dt = m a (fixed mass)."),
    "newton": con("sl-d2", "Newton", "1 N = 1 kg m s⁻²."),
    "second-law-points": con("sl-l1", "Points about the second law", "Vector; external force; local."),
    "net-force": con("sl-tr1", "Net force", "F is the net external force; ma is not a force."),
    "impulse": con("im-d1", "Impulse", "F Δt = Δp; unit N s."),
    "impulse-area": con("im-p2", "Impulse as area", "Area under the F–t graph."),
}

NOTE_45 = note("4.5", "08a5f9cc-9b38-47c9-afe7-a6b0d01fe7b1", "Newton’s second law of motion", [
    sub("momentum", "1aa939e0-c33f-46bc-b756-740baa655c6f", "Momentum", momentum),
    sub("second-law", "5faee84d-7c08-4ac4-b0ab-fe04a4f8ee88", "The second law and F = ma", second),
    sub("impulse", "9dbe6853-9d72-414a-8d80-c7b22babbf21", "Impulse", impulse),
], concepts_45, [
    r"Momentum $\mathbf{p} = m\mathbf{v}$ is a vector; changing its size or direction needs a force.",
    r"Second law: $\mathbf{F} = d\mathbf{p}/dt = m\mathbf{a}$ (fixed mass); 1 N = 1 kg m s$^{-2}$.",
    r"$\mathbf{F}$ is the net external force; $m\mathbf{a}$ is its effect, not a separate force.",
    "It is a vector law: a force changes only the velocity component along itself.",
    "It is local: the force here and now sets the acceleration here and now.",
    r"Impulse $= \mathbf{F}\Delta t = \Delta\mathbf{p}$ = area under the F–t graph; unit N s.",
    "A longer stopping time means a smaller force for the same change in momentum.",
])
