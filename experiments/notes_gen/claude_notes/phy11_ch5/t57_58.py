from build import *

# ============================================================== 5.7 The concept of potential energy
stored = [
    D("pe-d1", "Potential energy", r"The **stored energy** a body has by virtue of its **position or configuration**. Left to itself, "
      r"the body releases this stored energy as **kinetic energy**.", quick="Potential energy: stored by position or configuration; released as kinetic energy.",
      c=["pe-def"]),
    T("pe-t1", ["Example", "What stores the energy", "How it is released"], [
        ["Stretched bow-string", "Its stretched configuration", "The arrow flies off at great speed"],
        ["Fault lines in the earth's crust", "Rocks strained like **compressed springs**", "When they readjust: an **earthquake**"],
        ["A ball raised to a height", "Its position above the ground", "It falls with increasing speed"],
    ], title="Potential energy in everyday life", quick="Bow-string, fault lines (earthquakes), raised ball.", c=["pe-examples"]),
    P("pe-p1", r"The word *potential* suggests a **capacity for action**. Potential energy is energy that is ready to become motion; "
               r"the next subtopics make this precise for gravity and then for any force of this kind.", c=["pe-def"]),
    CHK("pe-chk", [
        ("Potential energy is energy that a body has because of its:", ["speed", "position or configuration", "temperature", "momentum"], 1,
         "It is stored by position (a raised ball) or configuration (a stretched string)."),
        ("The energy that is released as an earthquake was stored in the earth's crust as:", ["kinetic energy", "potential energy",
                                                                                               "heat", "sound"], 1,
         "Strained fault lines act like compressed springs: stored potential energy."),
    ]),
]

grav = [
    P("pg-p1", r"Near the earth's surface ($h \ll R_E$) the gravitational force on a ball is $mg$, with $g$ treated as constant. Take "
               r"**upward as positive**. An external agency that raises the ball slowly through $h$ does work $mgh$ against gravity; "
               r"this work is **stored** as gravitational potential energy.", c=["gpe"]),
    FX("pg-fx", "Gravitational potential energy (near the earth)", r"V(h) = mgh",
       quick=r"$V(h) = mgh$, measured from a chosen zero ($h = 0$).",
       where=[["m", "mass (kg)"], ["g", r"acceleration due to gravity, about $9.8$ m s$^{-2}$"], ["h", "height above the chosen zero level (m)"]],
       note=r"V(h) is the negative of the work done by gravity in raising the body to h.", c=["gpe"]),
    DER("pg-der", "From the potential energy back to the force, and to kinetic energy", r"$V(h) = mgh$ with upward positive",
        [(r"F = -\frac{d}{dh}V(h) = -mg", "the force is the negative slope of V(h)"),
         (r"\text{negative sign} \Rightarrow \text{downward}", "gravity points down"),
         (r"v^2 = 2gh", "released from h, speed just before reaching the ground (kinematics)"),
         (r"\tfrac{1}{2}mv^2 = mgh", "multiply by m/2")],
        r"\tfrac{1}{2}mv^2 = mgh", quick=r"$F = -dV/dh = -mg$; falling through $h$: $\tfrac{1}{2}mv^2 = mgh$.", c=["gpe-to-ke"]),
    P("pg-p2", r"So the potential energy at height $h$ shows up as **kinetic energy** on reaching the ground. Potential energy makes "
               r"sense only for forces where the work done against them is **stored up**; when the constraint is removed, it "
               r"reappears as kinetic energy.", c=["gpe-to-ke"]),
    TRAP("pg-tr1", r"$V = mgh$ holds only **near the earth's surface** ($h \ll R_E$), where $g$ is constant. For large heights you need "
                   r"the law of gravitation (Chapter 7).", quick=r"$mgh$ only for $h \ll R_E$.", c=["gpe"]),
    CHK("pg-chk", [
        (r"A 2 kg book is lifted 3 m. Taking $g = 10$ m s$^{-2}$, the gain in its potential energy is:", ["6 J", "15 J", "30 J", "60 J"], 3,
         r"$V = mgh = 2\times10\times3 = 60$ J."),
        (r"From $V(h) = mgh$, the force $F = -dV/dh$ is:", [r"$+mg$, upward", r"$-mg$, downward", r"$mgh$", "zero"], 1,
         r"$dV/dh = mg$, so $F = -mg$: downward, with upward taken positive."),
    ]),
]

relation = [
    D("pr-d1", "Force from potential energy", r"For a force $F(x)$ that has a potential energy $V(x)$ (in one dimension), the force is "
      r"the **negative derivative** of the potential energy: $F(x) = -\dfrac{dV}{dx}$.", r"F(x) = -\frac{dV}{dx}",
      quick=r"$F(x) = -dV/dx$: the force points towards lower potential energy.", c=["force-from-v"]),
    DER("pr-der", "Work done by such a force", r"$F(x) = -dV/dx$",
        [(r"\int_{x_i}^{x_f} F(x)\,dx = -\int_{V_i}^{V_f} dV", "integrate both sides over the displacement"),
         (r"= V_i - V_f", "the work depends only on the end values of V")],
        r"W = \int_{x_i}^{x_f} F(x)\,dx = V_i - V_f", quick=r"$W = V_i - V_f$: work by the force = decrease in potential energy.", c=["work-v"]),
    L("pr-l1", [
        r"Over a small step: $\Delta V = -F(x)\,\Delta x$. The change in potential energy is the **negative** of the work done by the force.",
        r"Dimensions of potential energy: $[ML^2T^{-2}]$, unit joule, the same as kinetic energy and work.",
        r"Gravity raised through $h$: $W_g = -mgh$, so $\Delta V = +mgh$.",
    ], title="Read the relation three ways", quick=r"$\Delta V = -F\,\Delta x$; joule; $[ML^2T^{-2}]$.", c=["work-v"]),
    TIP("pr-tip", r"Sign check: if the force does **positive** work (the body moves with the force), the potential energy **falls**; "
                  r"lifting against gravity (gravity does negative work) **raises** it."),
    CHK("pr-chk", [
        (r"If $V(x) = 3x^2$ J (x in m), the force at $x = 2$ m is:", ["12 N", "−12 N", "6 N", "−6 N"], 1,
         r"$F = -dV/dx = -6x = -12$ N."),
        ("The work done by such a force from xi to xf equals:", [r"$V_f - V_i$", r"$V_i - V_f$", r"$V_i + V_f$", "zero always"], 1,
         r"$\int F\,dx = -\int dV = V_i - V_f$: the decrease in potential energy."),
    ]),
]

conservative = [
    P("pc-p1", r"From the top of a **smooth** inclined plane of height $h$, a body reaches the bottom with speed $\sqrt{2gh}$, "
               r"**whatever the angle** of the incline. It gains kinetic energy $mgh$ no matter which path it took down. A force "
               r"with this property is called **conservative**.", c=["conservative-def"]),
    F("fig-incline", "incline_energy", {"h": 5, "theta": 30, "mu": 0, "m": 2},
      r"Slide $\theta$: with no friction the speed at the bottom stays $\sqrt{2gh}$. Add friction ($\mu$) and energy is lost: friction is non-conservative.",
      c=["conservative-def"], controls=["theta", "h", "mu"]),
    P("pc-p2", r"Change {{fig-incline.angle|the angle of the incline}}: the {{fig-incline.slope|path down the slope}} gets longer or "
               r"shorter, but gravity's work depends only on {{fig-incline.height|the height}} $h$. Friction is different: its work grows "
               r"with the path length, so it cannot be stored as potential energy.", c=["conservative-def"]),
    T("pc-t1", ["A force is conservative if…", "In symbols"], [
        [r"it can be derived from a scalar potential energy $V(x)$", r"$F(x) = -\dfrac{dV}{dx}$"],
        ["the work it does depends **only on the end points**, not on the path", r"$W = K_f - K_i = V(x_i) - V(x_f)$"],
        ["the work it does around any **closed path** is zero", r"$W_{\text{closed}} = 0$ (since $x_i = x_f$)"],
    ], title="Three equivalent ways to recognise a conservative force", quick="Conservative: F = −dV/dx; path independent; zero work round a closed path.",
       c=["conservative-tests"]),
    T("pc-t2", ["Conservative", "Non-conservative"], [
        ["Gravity (near the earth)", "Friction"], ["Spring force (ideal spring)", "Air resistance, viscous drag"],
        ["Has a potential energy $V(x)$", "Has **no** potential energy"],
        ["Work depends on end points only", "Work depends on the path taken"],
    ], title="Examples", quick="Gravity, spring: conservative. Friction, air drag: non-conservative.", c=["conservative-examples"]),
    TRAP("pc-tr1", r"**Not every force has a potential energy.** Friction's work over a closed path is not zero, so no $V(x)$ can be "
                   r"defined for it.", quick="Friction: no potential energy.", c=["conservative-examples"]),
    CHK("pc-chk", [
        ("Which force is non-conservative?", ["gravitational force", "spring force", "friction", "electrostatic force"], 2,
         "Friction's work depends on the path; it has no potential energy."),
        ("The work done by a conservative force around a closed path is:", ["always positive", "always negative", "zero", "equal to the path length"], 2,
         "W = V(xi) − V(xf) and the path returns to its start."),
    ], explain=("Why does a body sliding down a smooth incline reach the same speed at any angle?", [
        "Gravity is conservative: its work depends only on the start and end heights",
        r"Work by gravity from top to bottom is $mgh$ for every angle",
        "The normal force is perpendicular to the motion and does no work",
        r"So $\tfrac{1}{2}mv^2 = mgh$ and $v = \sqrt{2gh}$, independent of the angle"])),
]

pe_concepts = {
    "pe-def": con("pe-d1", "Potential energy", "Stored energy of position or configuration."),
    "pe-examples": con("pe-t1", "Examples of stored energy", "Bow-string, fault lines, a raised ball."),
    "gpe": con("pg-fx", "Gravitational potential energy", "V(h) = mgh near the earth (h ≪ R_E)."),
    "gpe-to-ke": con("pg-der", "From V to F and to K", "F = −dV/dh = −mg; ½mv² = mgh."),
    "force-from-v": con("pr-d1", "Force from potential energy", "F(x) = −dV/dx."),
    "work-v": con("pr-der", "Work and potential energy", "W = Vi − Vf; ΔV = −F Δx."),
    "conservative-def": con("pc-p1", "Conservative force", "Work independent of path (smooth incline: v = √2gh)."),
    "conservative-tests": con("pc-t1", "Tests for a conservative force", "F = −dV/dx; end points only; zero over a closed path."),
    "conservative-examples": con("pc-t2", "Conservative vs non-conservative", "Gravity, spring vs friction, air drag."),
}

NOTE_57 = note("5.7", "0a4442b7-f82e-466e-a29d-091dff00edf6", "The concept of potential energy", [
    sub("stored-energy", "0276b43a-378f-4a90-a2ea-f7c8f893aef9", "Definition and concept of stored energy", stored),
    sub("gravitational-pe", "5798a4de-eb9c-4f2e-ac94-039b9e7a2a18", "Gravitational potential energy", grav),
    sub("force-pe-relation", "e9fceb77-0357-4f38-a9a3-95b7cc098cc3", "Relation between force and potential energy", relation),
    sub("conservative-forces", "4a8a2e39-b458-4c4c-9750-937e7c90569d", "Conservative forces", conservative),
], pe_concepts, [
    "Potential energy: energy stored by position or configuration (bow-string, fault lines, raised ball).",
    r"Near the earth: $V(h) = mgh$; $F = -dV/dh = -mg$ (downward).",
    r"In general $F(x) = -dV/dx$, and the work $W = V_i - V_f$; $\Delta V = -F\,\Delta x$.",
    r"Released from $h$: $\tfrac{1}{2}mv^2 = mgh$, the potential energy reappears as kinetic energy.",
    r"Conservative force: derivable from $V(x)$, path-independent work, zero work round a closed path.",
    "Gravity and spring forces are conservative; friction and air drag are not (no potential energy).",
])

# ============================================================== 5.8 Conservation of mechanical energy
principle = [
    DER("cm-der", "Why K + V stays constant", r"a body moving through $\Delta x$ under a conservative force $F$",
        [(r"\Delta K = F(x)\,\Delta x", "work-energy theorem for a small step"),
         (r"-\Delta V = F(x)\,\Delta x", "the force is conservative, so it has a potential energy"),
         (r"\Delta K + \Delta V = 0", "subtract the two"),
         (r"\Delta(K + V) = 0", "the change in the sum is zero")],
        r"K_i + V(x_i) = K_f + V(x_f)", quick=r"$\Delta K = F\Delta x = -\Delta V \Rightarrow K + V$ is constant.", c=["mech-energy"]),
    FX("cm-fx", "Total mechanical energy", r"E = K + V(x) = \text{constant}",
       quick=r"$E = K + V$ is constant when only conservative forces do work.",
       where=[["E", "total mechanical energy"], ["K", r"kinetic energy $\tfrac{1}{2}mv^2$"], ["V(x)", "potential energy"]],
       note="Individually K and V change from point to point; their sum does not.", c=["mech-energy"]),
    D("cm-d1", "Principle of conservation of mechanical energy", "**The total mechanical energy of a system is conserved if the forces "
      "doing work on it are conservative.**", quick="E = K + V conserved when only conservative forces do work.", c=["conservation-principle"]),
    TRAP("cm-tr1", r"The principle needs **only conservative forces doing work**. A force that does no work (like a normal force or a "
                   r"string's tension perpendicular to the motion) is allowed; friction doing work breaks it.",
         quick="Only conservative forces may do work; zero-work forces are fine.", c=["conservation-principle"]),
    CHK("cm-chk", [
        ("Mechanical energy is conserved when:", ["no forces act", "only conservative forces do work", "the body moves at constant speed", "friction acts"], 1,
         r"Then $\Delta K = -\Delta V$ at every step, so $K + V$ is constant."),
        ("As a body falls freely, its kinetic energy rises by 30 J. Its potential energy:", ["rises by 30 J", "stays the same", "falls by 30 J", "falls by 60 J"], 2,
         r"$K + V$ is constant, so $\Delta V = -\Delta K = -30$ J."),
    ]),
]

freefall = [
    F("fig-fall", "free_fall_energy", {"H": 20, "h": 8, "m": 1},
      "A ball of mass m dropped from a cliff of height H (Fig. 5.5). Move h: the potential and kinetic bars trade places; their total E never changes.",
      c=["free-fall-energy"]),
    P("ff-p1", r"At {{fig-fall.ball-top|the top}} the energy is purely potential. At {{fig-fall.ball-h|height h}} it is partly "
               r"kinetic. At {{fig-fall.ball-ground|ground level}} it is entirely kinetic. Compare the "
               r"{{fig-fall.energy-U|potential bars}} with the {{fig-fall.energy-K|kinetic bars}}: one shrinks as the other grows.",
      c=["free-fall-energy"]),
    T("ff-t1", ["Position", "Potential energy", "Kinetic energy", "Total E"], [
        [r"Top (height $H$, $v = 0$)", r"$mgH$", "0", r"$E_H = mgH$"],
        [r"Height $h$ (speed $v_h$)", r"$mgh$", r"$\tfrac{1}{2}mv_h^2$", r"$E_h = mgh + \tfrac{1}{2}mv_h^2$"],
        [r"Ground (speed $v_f$)", "0", r"$\tfrac{1}{2}mv_f^2$", r"$E_0 = \tfrac{1}{2}mv_f^2$"],
    ], title="Energy at three heights (Eq. 5.11)", quick=r"$E_H = mgH$, $E_h = mgh + \tfrac{1}{2}mv_h^2$, $E_0 = \tfrac{1}{2}mv_f^2$, all equal.",
       c=["free-fall-energy"]),
    DER("ff-der", "Speeds from energy conservation", r"$E_H = E_h = E_0$ (gravity is conservative)",
        [(r"mgH = \tfrac{1}{2}mv_f^2", r"$E_H = E_0$"), (r"v_f = \sqrt{2gH}", "the result of free-fall kinematics, obtained without time"),
         (r"mgH = mgh + \tfrac{1}{2}mv_h^2", r"$E_H = E_h$")],
        r"v_h^2 = 2g(H - h)", quick=r"$v_f = \sqrt{2gH}$; $v_h^2 = 2g(H - h)$.", c=["free-fall-speeds"]),
    EX("ff-ex1", r"A ball is dropped from $H = 20$ m. Find its speed at $h = 8$ m and on reaching the ground. ($g = 9.8$ m s$^{-2}$)", [
        r"At $h = 8$ m: $v_h = \sqrt{2g(H - h)} = \sqrt{2\times9.8\times12} \approx 15.3$ m s$^{-1}$.",
        r"At the ground: $v_f = \sqrt{2gH} = \sqrt{2\times9.8\times20} \approx 19.8$ m s$^{-1}$.",
        "The mass cancels: every body dropped from 20 m lands at the same speed (no air resistance).",
    ], c=["free-fall-speeds"]),
    CHK("ff-chk", [
        ("A ball dropped from height H has speed v at the ground. At height H/2 its kinetic energy is:",
         ["all of its total energy", "half of its total energy", "a quarter of its total energy", "zero"], 1,
         r"At $H/2$, $V = mgH/2$ so $K = E - V = mgH/2$: half."),
        (r"The speed of a freely falling body after falling through 5 m ($g = 10$ m s$^{-2}$) is:", ["5 m/s", "10 m/s", "50 m/s", "100 m/s"], 1,
         r"$v = \sqrt{2gh} = \sqrt{100} = 10$ m/s."),
    ]),
]

circle = [
    P("vc-p1", r"**Example 5.7** A bob of mass $m$ hangs on a light string of length $L$. At the lowest point A it is given a horizontal "
               r"velocity $v_0$ just large enough to go round a semicircle, the string becoming slack **only at the top C**. Two forces "
               r"act: gravity and the tension $T$. The **tension does no work**: the bob's displacement is always perpendicular to the "
               r"string. So mechanical energy is conserved (take $V = 0$ at A).", c=["circle-setup"]),
    F("fig-circle", "vertical_circle", {"L": 1, "v0": 7, "m": 0.5},
      r"The bob in a vertical circle (Fig. 5.6). Lower $v_0$ below $\sqrt{5gL}$ and see where the string goes slack.", c=["circle-setup"]),
    P("vc-p2", r"At {{fig-circle.bob|the lowest point A}} the {{fig-circle.tension-a|tension}} must exceed the {{fig-circle.weight-a|weight}} "
               r"to supply the centripetal force. At {{fig-circle.point-c|the top C}} gravity alone supplies it when the string is just slack.",
      c=["circle-forces"]),
    DER("vc-der", "Least speed at the bottom for the circle", r"string just slack at C: $T_C = 0$",
        [(r"E_A = \tfrac{1}{2}mv_0^2", "at A, V = 0"),
         (r"E_C = \tfrac{1}{2}mv_C^2 + 2mgL", "at C, height 2L above A"),
         (r"mg = \frac{mv_C^2}{L}", r"at C gravity alone gives the centripetal force ($T_C = 0$)"),
         (r"E_C = \tfrac{1}{2}mgL + 2mgL = \tfrac{5}{2}mgL", r"substitute $v_C^2 = gL$"),
         (r"\tfrac{1}{2}mv_0^2 = \tfrac{5}{2}mgL", r"conservation: $E_A = E_C$")],
        r"v_0 = \sqrt{5gL}", quick=r"$v_0 = \sqrt{5gL}$, $v_C = \sqrt{gL}$, $v_B = \sqrt{3gL}$.", c=["circle-speeds"]),
    T("vc-t1", ["Point", "Height above A", "Speed", "Note"], [
        ["A (lowest)", "0", r"$v_0 = \sqrt{5gL}$", r"$T_A - mg = mv_0^2/L$, so $T_A = 6mg$"],
        ["B (string horizontal)", "L", r"$v_B = \sqrt{3gL}$", r"from $\tfrac{1}{2}mv_B^2 + mgL = \tfrac{5}{2}mgL$"],
        ["C (top)", "2L", r"$v_C = \sqrt{gL}$", r"$T_C = 0$: string just slack"],
    ], title="The three points", quick=r"$v_A^2 : v_B^2 : v_C^2 = 5 : 3 : 1$; $K_B/K_C = 3$.", c=["circle-speeds"]),
    FX("vc-fx", "Ratio of kinetic energies at B and C", r"\frac{K_B}{K_C} = \frac{\tfrac{1}{2}mv_B^2}{\tfrac{1}{2}mv_C^2} = \frac{3gL}{gL} = 3",
       quick=r"$K_B/K_C = 3$.", c=["circle-speeds"]),
    P("vc-p3", r"At C the string is slack and the velocity is **horizontal, to the left**. If the string were cut at that instant, the bob "
               r"would move as a **projectile** launched horizontally (like a rock kicked off a cliff). Otherwise it continues on the "
               r"circle and completes the revolution.", c=["circle-after-c"]),
    TRAP("vc-tr1", r"Do not include the tension in the energy equation: it is always perpendicular to the motion and does **zero work**. "
                   r"It enters only Newton's law for the centripetal force.", quick="Tension: no work; it appears only in the force equation.",
         c=["circle-setup"]),
    TOP("vc-top", r"Why is the least speed at the bottom $\sqrt{5gL}$ and not $\sqrt{4gL}$?",
        r"To rise $2L$ the bob needs $\tfrac{1}{2}mv_0^2 = 2mgL$, so $v_0 = \sqrt{4gL}$.",
        r"$\sqrt{4gL}$ would bring the bob to C with **zero** speed, but at C it still needs $v_C^2 = gL$ to stay on the circle (gravity "
        r"supplies the centripetal force). Energy: $\tfrac{1}{2}mv_0^2 = 2mgL + \tfrac{1}{2}mgL$, so $v_0 = \sqrt{5gL}$.",
        "The topper remembers that the bob must still be moving at the top.", c=["circle-speeds"]),
    CHK("vc-chk", [
        ("For a bob on a string of length L to just complete the vertical circle, its speed at the lowest point must be:",
         [r"$\sqrt{2gL}$", r"$\sqrt{3gL}$", r"$\sqrt{4gL}$", r"$\sqrt{5gL}$"], 3, r"Energy plus $mg = mv_C^2/L$ at the top give $v_0 = \sqrt{5gL}$."),
        ("In Example 5.7, the tension in the string does no work because:", ["the string is light", "it is perpendicular to the bob's displacement",
                                                                             "it is zero everywhere", "the bob moves at constant speed"], 1,
         "The displacement is along the circle, the tension along the radius."),
    ], explain=("Find the speed of the bob at B in Example 5.7.", [
        r"Total energy at A: $E = \tfrac{1}{2}mv_0^2 = \tfrac{5}{2}mgL$",
        "At B the bob is a height L above A",
        r"$\tfrac{1}{2}mv_B^2 + mgL = \tfrac{5}{2}mgL$",
        r"$v_B^2 = 3gL$, so $v_B = \sqrt{3gL}$"])),
]

cons_concepts = {
    "mech-energy": con("cm-fx", "Total mechanical energy", "E = K + V constant under conservative forces."),
    "conservation-principle": con("cm-d1", "Principle of conservation", "Conserved if the forces doing work are conservative."),
    "free-fall-energy": con("ff-t1", "Energy of a falling ball", "mgH = mgh + ½mv_h² = ½mv_f²."),
    "free-fall-speeds": con("ff-der", "Speeds from energy", "v_f = √(2gH); v_h² = 2g(H − h)."),
    "circle-setup": con("vc-p1", "Bob in a vertical circle", "Tension does no work; mechanical energy is conserved."),
    "circle-forces": con("vc-p2", "Forces at the bottom and top", "T_A − mg = mv₀²/L; at C mg = mv_C²/L."),
    "circle-speeds": con("vc-der", "Speeds at A, B, C", "√(5gL), √(3gL), √(gL); K_B/K_C = 3."),
    "circle-after-c": con("vc-p3", "After the top", "Velocity horizontal; projectile if the string is cut."),
}

NOTE_58 = note("5.8", "4e3f7731-1dcb-455a-8c01-88f785b867d6", "The conservation of mechanical energy", [
    sub("conservation-principle", "b6b0ba24-7aee-47fc-ac0d-24157808b3e4", "Principle of conservation of total mechanical energy", principle),
    sub("free-fall-energy", "db3d2b07-c20a-4f3c-b8f4-c8ccbeb605ab", "Energy transformation of a freely falling body", freefall),
    sub("vertical-circle", "963e9870-116d-41e8-8e84-b683a9f5813e", "Motion in a vertical circle", circle),
], cons_concepts, [
    r"$\Delta K = F\Delta x = -\Delta V$ for a conservative force, so $E = K + V$ is constant.",
    "Mechanical energy is conserved if the forces doing work are conservative (zero-work forces are allowed).",
    r"Free fall: $mgH = mgh + \tfrac{1}{2}mv_h^2 = \tfrac{1}{2}mv_f^2$; $v_f = \sqrt{2gH}$, $v_h^2 = 2g(H - h)$.",
    "Vertical circle: tension does no work; the least speed at the bottom is $\\sqrt{5gL}$.",
    r"Speeds: $v_A = \sqrt{5gL}$, $v_B = \sqrt{3gL}$, $v_C = \sqrt{gL}$; $K_B/K_C = 3$; $T_A = 6mg$.",
    "At the top the string is just slack; if cut there, the bob becomes a horizontal projectile.",
])
