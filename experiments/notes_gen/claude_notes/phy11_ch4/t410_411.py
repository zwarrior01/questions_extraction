from build import *

# ============================================================== 4.10 Circular motion
centripetal = [
    P("cp-p1", r"Chapter 3 showed that a body moving in a circle of radius $R$ at constant speed $v$ has an acceleration $v^2/R$ towards the "
               r"centre. By the second law, a **net force towards the centre** must produce it.", c=["centripetal-force"]),
    FX("cp-fx", "Centripetal force", r"f_c = \frac{mv^2}{R}", quick=r"$f_c = mv^2/R$, towards the centre (Eq. 4.16).",
       where=[["m", "mass of the body"], ["v", "its speed"], ["R", "radius of the circle"]],
       note=r"In terms of angular speed, $f_c = m\omega^2 R$.", c=["centripetal-force"]),
    BF("phy11-04-fig-4-4", r"A stone whirled in a horizontal circle: {{@fig-4-4:v|its velocity}} keeps turning, and "
       r"{{@fig-4-4:a|the tension in the string, towards the centre,}} supplies the centripetal force.", c=["centripetal-force"]),
    T("cp-t1", ["Circular motion", "What provides the centripetal force"], [
        [r"{{@fig-4-4:circle|A stone whirled on a string}}", r"{{@fig-4-4:a|tension}} in the string"],
        ["A planet around the Sun", "the Sun's gravitational pull"],
        ["A car turning on a level road", "**friction** between the tyres and the road"],
        ["A car on a banked road", "the horizontal parts of the **normal force** (and friction)"],
    ], title="Centripetal force is a role, not a new kind of force", quick="Centripetal force is supplied by tension, gravity, friction or the normal force.",
       c=["centripetal-role"]),
    TRAP("cp-tr1", r"Never add \"the centripetal force\" as an extra force in a free-body diagram. It is just the name for the **net** force "
                   r"towards the centre, and some real force (tension, friction, gravity, normal force) must supply it.",
         quick="Centripetal force = the net inward force from real forces; never an extra force.", c=["centripetal-role"]),
    TRAP("cp-tr2", r"On a merry-go-round you **feel** pushed outward, but every part of your body is acted on by an **inward** force. The "
                   r"outward \"feeling\" is the direction of impending motion, not a force.", quick="The outward 'feeling' in circular motion is not a force.",
         c=["centripetal-role"]),
    CHK("cp-chk", [
        ("A 0.5 kg stone moves in a horizontal circle of radius 1 m at 4 m/s. The tension in the string is:", ["2 N", "8 N", "16 N", "4 N"], 1,
         r"$T = mv^2/R = 0.5 \times 16/1 = 8$ N."),
        ("For a planet orbiting the Sun, the centripetal force is provided by:", ["friction", "the Sun's gravity", "a tension", "the planet's inertia"], 1,
         "Gravity is the real force pointing to the centre."),
    ]),
]

level = [
    BF("phy11-04-fig-4-14", r"(a) A car on a level turn: {{@fig-4-14/a-fbd:force-f|friction $f$}} points to the centre; "
       r"{{@fig-4-14/a-fbd:force-n|$N$}} balances {{@fig-4-14/a-fbd:force-mg|$mg$}}. (b) On a banked road {{@fig-4-14/b-fbd:components|the "
       r"horizontal parts of $N$ and $f$}} provide the centripetal force.", c=["level-road"]),
    L("lv-l1", [
        r"{{@fig-4-14/a-fbd:force-mg|Weight $mg$}}, down.",
        r"{{@fig-4-14/a-fbd:force-n|Normal reaction $N$}}, up. No vertical acceleration, so $N = mg$ (Eq. 4.17).",
        r"{{@fig-4-14/a-fbd:force-f|Friction $f$}}, along the road surface towards the centre: it is the **only** horizontal force, so it "
        r"must supply $mv^2/R$. It is **static** friction, opposing the car's impending slide outward.",
    ], style="number", title="Forces on a car turning on a level road", quick=r"Level road: $N = mg$; static friction supplies $mv^2/R$.",
       c=["level-road"]),
    DER("lv-der", "Maximum safe speed on a level road", r"$f = \dfrac{mv^2}{R}$ and $f \le \mu_s N$ with $N = mg$",
        [(r"\frac{mv^2}{R} \le \mu_s mg", "friction can supply at most its limiting value"),
         (r"v^2 \le \mu_s R g", "cancel m: the result does not depend on the mass of the car")],
        r"v_{\max} = \sqrt{\mu_s R g}", quick=r"Level road: $v_{\max} = \sqrt{\mu_s R g}$ (Eq. 4.18), independent of mass.", c=["level-road"]),
    EX("lv-ex1", r"**Example 4.10** A cyclist at 18 km/h on a level road takes a sharp circular turn of radius 3 m without slowing down. "
                 r"$\mu_s = 0.1$. Will the cyclist slip?", [
        r"Friction alone provides the centripetal force; no slipping needs $v^2 \le \mu_s R g$.",
        r"$\mu_s R g = 0.1 \times 3 \times 9.8 = 2.94$ m$^2$ s$^{-2}$; $v = 18$ km/h $= 5$ m s$^{-1}$, so $v^2 = 25$ m$^2$ s$^{-2}$.",
        r"$25 > 2.94$: the condition fails, and **the cyclist slips**. The turn is too sharp for that speed.",
    ], c=["level-road"]),
    CHK("lv-chk", [
        (r"A car of mass 800 kg turns on a level road of radius 40 m with $\mu_s = 0.3$ ($g = 10$). Its maximum safe speed is:", ["12 m/s", "11 m/s", "6 m/s", "20 m/s"], 1,
         r"$v_{\max} = \sqrt{0.3 \times 40 \times 10} = \sqrt{120} \approx 11$ m/s; the mass does not matter."),
        ("On a level road, the centripetal force on a turning car is provided by:", ["the normal force", "the weight", "static friction", "the engine"], 2,
         "Friction is the only horizontal force."),
    ]),
]

banked = [
    P("bk-p1", r"Tilting the road towards the centre (**banking**) lets {{@fig-4-14/b-fbd:force-n|the normal force}} help: its horizontal part "
               r"points to the centre. Then less, or no, friction is needed.", c=["banked-road"]),
    DER("bk-der", "Maximum speed on a banked road", r"bank angle $\theta$; at the maximum speed friction acts down the slope with $f = \mu_s N$",
        [(r"N\cos\theta = mg + f\sin\theta", "vertical: no vertical acceleration (Eq. 4.19a)"),
         (r"N\sin\theta + f\cos\theta = \frac{mv^2}{R}", "horizontal: the parts of N and f towards the centre (Eq. 4.19b)"),
         (r"N = \frac{mg}{\cos\theta - \mu_s\sin\theta}", r"put $f = \mu_s N$ in the vertical equation"),
         (r"\frac{mg(\sin\theta + \mu_s\cos\theta)}{\cos\theta - \mu_s\sin\theta} = \frac{mv_{\max}^2}{R}", "substitute into the horizontal equation")],
        r"v_{\max} = \sqrt{Rg\,\frac{\mu_s + \tan\theta}{1 - \mu_s\tan\theta}}",
        quick=r"Banked: $v_{\max} = \sqrt{Rg(\mu_s + \tan\theta)/(1 - \mu_s\tan\theta)}$ (Eq. 4.21), larger than on a level road.",
        c=["banked-road"]),
    FX("bk-fx", "Optimum speed (no friction needed)", r"v_o = \sqrt{Rg\tan\theta}",
       quick=r"$v_o = \sqrt{Rg\tan\theta}$: the normal force alone supplies $mv^2/R$ (Eq. 4.22).",
       note=r"Put $\mu_s = 0$ in Eq. 4.21. Driving at $v_o$ causes little wear of the tyres. Below $v_o$ friction acts **up** the slope; a car can be parked on the bank only if $\tan\theta \le \mu_s$.",
       c=["optimum-speed"]),
    EX("bk-ex1", r"**Example 4.11** A circular racetrack of radius 300 m is banked at $15^\circ$; $\mu_s = 0.2$. Find (a) the optimum speed to "
                 r"avoid wear of the tyres, (b) the maximum permissible speed.", [
        r"(a) At the optimum speed {{@fig-4-14/b-fbd:force-n|the normal force}} alone provides the centripetal force: "
        r"$v_o = \sqrt{Rg\tan\theta} = \sqrt{300 \times 9.8 \times 0.268} \approx 28.1$ m s$^{-1}$.",
        r"(b) $v_{\max} = \sqrt{Rg\,\dfrac{\mu_s + \tan\theta}{1 - \mu_s\tan\theta}} = \sqrt{2940 \times \dfrac{0.2 + 0.268}{1 - 0.054}} = \sqrt{2940 \times 0.494} \approx 38.1$ m s$^{-1}$.",
        r"Banking raises the safe speed well above the level-road value $\sqrt{\mu_s R g} \approx 24$ m s$^{-1}$.",
    ], c=["banked-road"]),
    TOP("bk-top", "Why are roads banked at curves?", "To make the car go faster.",
        r"On a level road only friction can supply the centripetal force, so the safe speed is limited to $\sqrt{\mu_s R g}$ and the tyres wear. "
        r"Banking makes the horizontal part of the **normal force** point to the centre. At the optimum speed $\sqrt{Rg\tan\theta}$ no friction "
        r"is needed at all, and the maximum safe speed rises.", "The topper names the force that changes role and gives both speeds.",
        c=["banked-road"]),
    CHK("bk-chk", [
        ("A frictionless banked road of radius 90 m is designed for 30 m/s (g = 10). The banking angle is:", ["30°", "37°", "45°", "60°"], 2,
         r"$\tan\theta = v^2/Rg = 900/900 = 1$."),
        ("Below the optimum speed on a banked road, friction on the car acts:", ["down the slope", "up the slope", "along the road", "not at all"], 1,
         "The car tends to slide down the bank, so friction opposes that."),
    ], explain=("Explain how banking a road reduces the need for friction when a car turns.", [
        r"Turning needs a net force $mv^2/R$ towards the centre",
        "On a level road only friction can provide it",
        "On a banked road the normal force is tilted, so its horizontal part points to the centre",
        r"At $v = \sqrt{Rg\tan\theta}$ this alone is enough and no friction is needed"])),
]

concepts_410 = {
    "centripetal-force": con("cp-fx", "Centripetal force", "mv²/R towards the centre."),
    "centripetal-role": con("cp-t1", "A role, not a force", "Supplied by tension, gravity, friction or N."),
    "level-road": con("lv-der", "Level road", "v_max = √(μs R g)."),
    "banked-road": con("bk-der", "Banked road", "v_max = √(Rg(μs + tan θ)/(1 − μs tan θ))."),
    "optimum-speed": con("bk-fx", "Optimum speed", "v_o = √(Rg tan θ), no friction needed."),
}

NOTE_410 = note("4.10", "8a8aa9d4-5c93-4745-85a0-a0b7a06ca19e", "Circular motion", [
    sub("centripetal", "a11e6c1c-4b4f-477d-8e7a-64eaddb3a456", "Centripetal force", centripetal),
    sub("level-road", "84b7ebb4-5c42-4821-aa2b-111dffcee02d", "A car on a level road", level),
    sub("banked-road", "79387d7d-fe94-4e13-a626-094b33517ee2", "A car on a banked road", banked),
], concepts_410, [
    r"Circular motion needs a net inward force $mv^2/R$: the centripetal force.",
    "It is supplied by a real force: tension, gravity, friction or the normal force.",
    r"Level road: static friction supplies it; $v_{\max} = \sqrt{\mu_s R g}$, independent of mass.",
    r"Banked road: $v_{\max} = \sqrt{Rg(\mu_s + \tan\theta)/(1 - \mu_s\tan\theta)}$, higher than on a level road.",
    r"Optimum speed $v_o = \sqrt{Rg\tan\theta}$: no friction needed, least tyre wear.",
    r"Example 4.11: $v_o \approx 28.1$ m/s, $v_{\max} \approx 38.1$ m/s.",
])

# ============================================================== 4.11 Solving problems in mechanics
method = [
    P("sm-p0", r"The three laws are the foundation of mechanics, and with them a large variety of problems can be handled. A typical "
               r"problem involves an assembly of bodies pushing and pulling on each other, each also feeling the force of gravity.", c=["system"]),
    D("sm-d1", "System and environment", r"In an assembly of bodies, the **system** is the part you choose to study; everything else (and any "
      r"other agency of force) is the **environment**. The laws of motion apply to any chosen part, **provided** you include all the forces "
      r"on it from the rest.", quick="System = the chosen part; environment = the rest; include every force on the system.", c=["system"]),
    L("sm-l1", [
        "Draw a diagram of the whole assembly: bodies, links, supports.",
        "Choose a convenient part as the system.",
        r"Draw its **free-body diagram**: the system alone with **all forces on it** by the environment. Do **not** include forces the system "
        r"exerts on the environment. (A free-body diagram does not mean the net force is zero.)",
        "Mark the forces you know (size or direction, e.g. tension along a string); treat the rest as unknowns.",
        r"If needed, repeat for another part, using the third law: if the force on A by B is $\mathbf{F}$, the force on B by A is $-\mathbf{F}$.",
    ], style="number", title="A systematic method", quick="Diagram → choose system → free-body diagram (forces ON it) → knowns/unknowns → repeat with third law.",
       c=["method"]),
    BF("phy11-04-fig-4-15", r"(a) {{@fig-4-15/a:body|A 2 kg block}} on a soft floor; (b) its free-body diagram: {{@fig-4-15/b:force-r|$R$}} up, "
       r"{{@fig-4-15/b:force-20-n|20 N}} down. (c) With a 25 kg cylinder on top, {{@fig-4-15/c:acceleration|the floor yields}}; (d) the system's "
       r"free-body diagram: {{@fig-4-15/d:force-r|$R'$}} up, {{@fig-4-15/d:force-270-n|270 N}} down.", c=["method"]),
    EX("sm-ex1", r"**Example 4.12** A 2 kg wooden block rests on a soft floor. A 25 kg iron cylinder is placed on it; the floor yields steadily "
                 r"and both go down with acceleration 0.1 m s$^{-2}$. Find the action of the block on the floor (a) before and (b) after the floor "
                 r"yields ($g = 10$ m s$^{-2}$).", [
        r"(a) Block at rest ({{@fig-4-15/b:body|diagram b}}): {{@fig-4-15/b:force-20-n|weight 20 N}} down, {{@fig-4-15/b:force-r|normal force $R$}} "
        r"up. First law: $R = 20$ N. By the third law the block pushes the floor down with **20 N**.",
        r"(b) System (block + cylinder) ({{@fig-4-15/d:body|diagram d}}): {{@fig-4-15/d:force-270-n|weight 270 N}} down, {{@fig-4-15/d:force-r|$R'$}} "
        r"up; the forces between block and cylinder are internal and left out. Second law: $270 - R' = 27 \times 0.1$, so $R' = 267.3$ N.",
        r"By the third law the system pushes the floor down with **267.3 N**, less than its weight, because it is accelerating downward.",
    ], c=["method"]),
    BF("phy11-04-extra-lift-scale", r"The same idea in a lift: {{@extra-lift-scale:scale|the scale}} reads {{@extra-lift-scale/fb:force-n|the normal "
       r"force $N$}}, not {{@extra-lift-scale/fb:force-mg|the weight}}. $N = m(g + a)$: more while accelerating up, less while accelerating down.",
       c=["normal-not-weight"]),
    TRAP("sm-tr1", r"$mg = R$ for a body on a floor holds **only in equilibrium**. When the body accelerates (a lift, the yielding floor above) "
                   r"they differ. And their equality, when it holds, has nothing to do with the third law.",
         quick="mg = R only in equilibrium; not a third-law statement.", c=["normal-not-weight"]),
    BF("phy11-04-extra-atwood", r"Applying the method to two connected blocks: {{@extra-atwood:forces|tension and weight on each block}}, "
       r"{{@extra-atwood:string|one string}} so the same $T$ and the same size of acceleration $a = (m_2 - m_1)g/(m_1 + m_2)$.", c=["method"]),
    CHK("sm-chk", [
        ("A free-body diagram of a chosen system should show:", ["all forces in the assembly", "only forces on the system by the environment",
          "forces the system exerts on others", "internal forces of the system"], 1, "Only external forces acting on the system."),
        ("In Example 4.12(b), the normal force from the floor is:", ["270 N", "267.3 N", "272.7 N", "20 N"], 1, r"$R' = 270 - 2.7 = 267.3$ N."),
        (r"A 60 kg person stands on a scale in a lift accelerating upward at $2$ m/s$^2$ ($g = 10$). The scale reads:", ["480 N", "600 N", "720 N", "120 N"], 2,
         r"$N = m(g + a) = 60 \times 12 = 720$ N."),
    ]),
]

pairs = [
    P("ap-p1", r"Example 4.12 is a good place to sort out action–reaction pairs, because two forces on the same body that look equal and "
               r"opposite are **not** a pair.", c=["pairs-411"]),
    T("ap-t1", ["Case", "Action", "Reaction (equal and opposite, on the other body)"], [
        ["(a)", r"gravity on the block by the Earth ({{@fig-4-15/b:force-20-n|20 N}} down)", "gravity on the Earth by the block, 20 N up"],
        ["(a)", "force on the floor by the block", r"force on the block by the floor ({{@fig-4-15/b:force-r|$R$}})"],
        ["(b)", r"gravity on the system by the Earth ({{@fig-4-15/d:force-270-n|270 N}})", "gravity on the Earth by the system, 270 N up"],
        ["(b)", "force on the floor by the system", r"force on the system by the floor ({{@fig-4-15/d:force-r|$R'$}})"],
        ["(b)", "force on the block by the cylinder", "force on the cylinder by the block"],
    ], title="The action–reaction pairs in Example 4.12", quick="Each pair: two bodies, equal and opposite. Weight and R on the block are not a pair.",
       c=["pairs-411"]),
    TRAP("ap-tr1", r"The block's weight and the floor's normal force on it are equal and opposite in (a) only because the block is at rest; in (b) "
                   r"they are not even equal (270 N and 267.3 N). They act on the same body, so they are **never** an action–reaction pair.",
         quick="Same body ⇒ never an action–reaction pair.", c=["pairs-411"]),
    L("ap-l1", [
        "Every force is an interaction between **two** bodies: describe it as \"force on A by B\".",
        "Its reaction is \"force on B by A\": same size, opposite direction, same kind of force, at the same instant.",
        "Names like friction, normal reaction, tension, drag, thrust, buoyancy, weight and centripetal force are all just **forces** in particular contexts.",
        "Living things obey the same laws: you need an external force (friction) to accelerate yourself.",
    ], title="Good habits with forces", quick="Say 'force on A by B'; the reaction is 'force on B by A'.", c=["pairs-411"]),
    CHK("ap-chk", [
        ("Which pair is an action–reaction pair for a book resting on a table?", ["weight of the book and normal force on the book",
          "force on the table by the book and force on the book by the table", "weight of the book and weight of the table",
          "normal force on the book and friction on the book"], 1, "The two forces act on different bodies and describe one interaction."),
        ("Action and reaction forces are always:", ["on the same body", "of different kinds", "equal, opposite and on different bodies", "one after the other"], 2,
         "That is the third law."),
    ]),
]

concepts_411 = {
    "system": con("sm-d1", "System and environment", "Apply the laws to any chosen part, with all forces on it."),
    "method": con("sm-l1", "Method", "Diagram, system, free-body diagram, unknowns, third law."),
    "normal-not-weight": con("sm-tr1", "Normal force ≠ weight", "mg = R only in equilibrium."),
    "pairs-411": con("ap-t1", "Action–reaction pairs", "On two different bodies; never two forces on one body."),
}

NOTE_411 = note("4.11", "3d53a5a3-71d8-442b-ad6c-b27b03a33226", "Solving problems in mechanics", [
    sub("system-fbd", "955f5c39-9aba-4b5c-8423-92d08775aba4", "System, environment and free-body diagrams", method),
    sub("action-reaction", "6a4e3f02-8848-42c4-b226-3d55ed4f0b8f", "Identifying action–reaction pairs", pairs),
], concepts_411, [
    "Choose a system; everything else is the environment.",
    "Draw its free-body diagram: all forces on it, none that it exerts.",
    "Use the third law to link the free-body diagrams of different parts.",
    "Example 4.12: R = 20 N at rest; R′ = 267.3 N while accelerating down.",
    "mg = R only in equilibrium (not a third-law result); a lift scale reads N = m(g + a).",
    "Two forces on the same body are never an action–reaction pair.",
])
