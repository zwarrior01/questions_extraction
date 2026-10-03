from build import *

# ============================================================== 5.4 Kinetic energy
ke_def = [
    D("ke-d1", "Kinetic energy", r"For an object of mass $m$ moving with velocity $\mathbf{v}$: $K = \tfrac{1}{2}m\,\mathbf{v}\cdot\mathbf{v} = \tfrac{1}{2}mv^2$. "
      r"It is a **scalar**, and it measures the **work an object can do by virtue of its motion**.", r"K = \tfrac{1}{2}m\,\mathbf{v}\cdot\mathbf{v} = \tfrac{1}{2}mv^2",
      quick=r"$K = \tfrac{1}{2}mv^2$: scalar; work a moving body can do.", c=["ke-formula"]),
    L("ke-l1", [
        r"$K \propto m$: double the mass, double $K$ (same speed).",
        r"$K \propto v^2$: double the speed, **four times** $K$.",
        r"$K \ge 0$ always; it is zero only at rest.",
        r"Direction does not matter: a body moving left or right at the same speed has the same $K$.",
    ], title="How K depends on mass and speed", quick=r"$K \propto m$, $K \propto v^2$; never negative; no direction.", c=["ke-dependence"]),
    P("ke-p1", "This idea is old and practical: a **fast-flowing stream** has been used to grind corn, and **sailing ships** use the "
               "kinetic energy of the wind.", c=["ke-formula"]),
    T("ke-t1", ["Object", "Mass (kg)", r"Speed (m s$^{-1}$)", "K (J)"], [
        ["Car", "2000", "25", r"$6.3\times10^{5}$"], ["Running athlete", "70", "10", r"$3.5\times10^{3}$"],
        ["Bullet", r"$5\times10^{-2}$", "200", r"$10^{3}$"], ["Stone dropped from 10 m", "1", "14", r"$10^{2}$"],
        ["Rain drop at terminal speed", r"$3.5\times10^{-5}$", "9", r"$1.4\times10^{-3}$"], ["Air molecule", r"$\approx 10^{-26}$", "500", r"$\approx 10^{-21}$"],
    ], title="Table 5.2 Typical kinetic energies", caption="A light bullet at 200 m/s carries more kinetic energy than a running athlete: speed counts squared.",
       quick=r"Car $\sim 6\times10^{5}$ J; athlete $\sim 3.5\times10^{3}$ J; bullet $\sim 10^{3}$ J.", c=["ke-examples"]),
    TRAP("ke-tr1", r"Kinetic energy depends on speed **squared**: comparing two bodies, check both $m$ and $v^2$. The bullet ($m = 0.05$ kg) "
                   r"has about a third of the athlete's kinetic energy although it is 1400 times lighter.", quick=r"Compare $mv^2$, not $m$ alone.",
         c=["ke-dependence"]),
    CHK("ke-chk", [
        ("Two bodies have equal masses; one moves three times as fast as the other. The ratio of their kinetic energies is:",
         ["3 : 1", "9 : 1", "1 : 3", r"$\sqrt{3}$ : 1"], 1, r"$K \propto v^2$, so $3^2 = 9$."),
        ("Kinetic energy is:", ["a vector along the velocity", "a scalar that can be negative", "a scalar, zero only at rest", "measured in newtons"], 2,
         r"$K = \tfrac{1}{2}mv^2 \ge 0$, in joules, with no direction."),
    ]),
]

ke_work = [
    P("km-p1", r"By the work-energy theorem, $K_f - K_i = W$. So kinetic energy is **the work a moving body can do** while it is "
               r"being stopped, and **the work that must be done on it** to bring it to its speed from rest.", c=["ke-measure"]),
    EX("km-ex1", r"**Example 5.4** A police officer fires a bullet of mass $50.0$ g at $200$ m s$^{-1}$ into soft plywood $2.00$ cm thick. "
                 r"The bullet comes out with only 10% of its initial kinetic energy. What is its emergent speed?", [
        r"Initial kinetic energy: $K_i = \tfrac{1}{2}mv^2 = \tfrac{1}{2}\times0.05\times200^2 = 1000$ J.",
        r"Final kinetic energy: $K_f = 0.1\times1000 = 100$ J.",
        r"Emergent speed: $\tfrac{1}{2}mv_f^2 = 100$ J, so $v_f = \sqrt{\dfrac{2\times100}{0.05}} = 63.2$ m s$^{-1}$.",
        r"The speed falls by about **68%**, not 90%: speed goes as $\sqrt{K}$, and $\sqrt{0.1} \approx 0.316$.",
    ], c=["ke-measure"]),
    F("fig-bullet", "energy_bars", {"states": [{"label": "entering", "K": 1000, "U": 0}, {"label": "leaving", "K": 100, "U": 0, "Q": 900}]},
      "The plywood takes 900 J of the bullet's 1000 J; 100 J of kinetic energy is left.", c=["ke-measure"]),
    TRAP("km-tr1", r"Losing 90% of the kinetic energy is **not** losing 90% of the speed. Since $v \propto \sqrt{K}$, keeping 10% of "
                   r"$K$ keeps $\sqrt{0.1} \approx 32\%$ of the speed.", quick=r"$v_f/v_i = \sqrt{K_f/K_i}$.", c=["ke-measure"]),
    CHK("km-chk", [
        ("A body keeps 25% of its kinetic energy. Its speed is now:", ["25% of the original", "50% of the original", "75% of the original", "6.25% of the original"], 1,
         r"$v \propto \sqrt{K}$ and $\sqrt{0.25} = 0.5$."),
        ("The kinetic energy of a moving body equals:",
         ["the work needed to bring it to rest from that speed, or to that speed from rest", "its momentum times its speed",
          "the force on it times the time", "its weight times its height"], 0,
         r"By the WE theorem, $\Delta K = W$: the work to start it, or the work it does while being stopped."),
    ], explain=("Explain why a bullet that keeps 10% of its kinetic energy keeps about 32% of its speed.", [
        r"$K = \tfrac{1}{2}mv^2$, so $v = \sqrt{2K/m}$", r"with the mass unchanged, $v$ is proportional to $\sqrt{K}$",
        r"the ratio of speeds is $\sqrt{K_f/K_i} = \sqrt{0.1}$", r"$\sqrt{0.1} \approx 0.316$, so about 32% of the speed remains (a 68% drop)"])),
]

ke_concepts = {
    "ke-formula": con("ke-d1", "Kinetic energy", "K = ½mv², a scalar."),
    "ke-dependence": con("ke-l1", "How K depends on m and v", "K ∝ m and K ∝ v²."),
    "ke-examples": con("ke-t1", "Typical kinetic energies", "Table 5.2: car, athlete, bullet, stone, raindrop, air molecule."),
    "ke-measure": con("km-p1", "Kinetic energy as work", "K = work done to bring the body to rest (WE theorem)."),
}

NOTE_54 = note("5.4", "44357a77-24e7-414f-9db9-4a15d757cdaf", "Kinetic energy", [
    sub("ke-definition", "fbb50a75-a1cf-4ff8-ac45-d364100da5cc", "Definition and expression for kinetic energy", ke_def),
    sub("ke-as-work", "d61740d2-73c9-4ae1-9a85-eb8a195c5204", "Work as a measure of kinetic energy", ke_work),
], ke_concepts, [
    r"$K = \tfrac{1}{2}mv^2$: a scalar, never negative, zero only at rest.",
    r"$K \propto m$ and $K \propto v^2$: double the speed, four times the energy.",
    "Kinetic energy is the work a moving body can do while being stopped (WE theorem).",
    r"Bullet: $K_i = 1000$ J; keeping 10% gives $v_f = 63.2$ m s$^{-1}$, a 68% drop in speed.",
    r"Speeds compare as $\sqrt{K}$: $v_f/v_i = \sqrt{K_f/K_i}$.",
])

# ============================================================== 5.5 Work done by a variable force
vf_graph = [
    P("vf-p1", r"A constant force is rare; most forces **vary** with position (a spring, a tiring person, air drag). For a force "
               r"$F(x)$ along $x$, the trick is to cut the motion into **small displacements** $\Delta x$ over which the force is "
               r"almost constant.", c=["variable-force"]),
    F("fig-strips", "force_area", {"fn": "2.2 + 2.2*(1 - exp(-0.45*x)) - 0.05*x", "x_max": 10, "y_max": 5, "xi": 1.5, "xf": 8.5, "strips": 6, "highlight": 2, "ticks": True, "unit": "J"},
      r"Work by a varying force as strips (Fig. 5.3). Increase the number of strips: the sum closes in on the exact area.", c=["strip-sum"],
      controls=["strips", "xi", "xf"]),
    P("vf-p2", r"Over one small step the force is nearly constant, so {{fig-strips.strip|one strip}} gives $\Delta W = F(x)\,\Delta x$, the "
               r"area of a thin rectangle. {{fig-strips.strips|All the strips}} together give the total work from "
               r"{{fig-strips.xi|$x_i$}} to {{fig-strips.xf|$x_f$}}.", c=["strip-sum"]),
    DER("vf-der", "From rectangles to an integral", r"a force $F(x)$ from $x_i$ to $x_f$",
        [(r"\Delta W = F(x)\,\Delta x", "over a small step the force is almost constant"),
         (r"W \cong \sum_{x_i}^{x_f} F(x)\,\Delta x", "add the rectangles (an approximation)"),
         (r"W = \lim_{\Delta x \to 0}\sum_{x_i}^{x_f} F(x)\,\Delta x", "let the steps shrink: the sum becomes exact"),
         (r"W = \int_{x_i}^{x_f} F(x)\,dx", "this limit is the definite integral")],
        r"W = \int_{x_i}^{x_f} F(x)\,dx", quick=r"$W = \int_{x_i}^{x_f} F(x)\,dx$, the limit of $\sum F\,\Delta x$.", c=["work-integral"]),
    TIP("vf-tip", r"In a question, \"work done by a variable force\" means either **integrate** $F(x)$ (when a formula is given) or "
                  r"**find the area** under the $F$–$x$ graph (when a graph is given)."),
    CHK("vf-chk", [
        (r"The work done by a variable force $F(x)$ from $x_i$ to $x_f$ is:", [r"$F(x_f) - F(x_i)$", r"$F(x_f)\,(x_f - x_i)$",
                                                                                 r"$\int_{x_i}^{x_f} F(x)\,dx$", r"$dF/dx$"], 2,
         r"Add $F\,\Delta x$ over the path and let $\Delta x \to 0$: the integral."),
        (r"Using more and thinner strips under an $F$–$x$ curve:", ["changes the work done", "brings the sum closer to the exact work",
                                                                     "always overestimates the work", "makes the force constant"], 1,
         r"As $\Delta x \to 0$ the sum of strips approaches the area under the curve."),
    ]),
]

vf_area = [
    D("va-d1", "Work as an area", r"The work done by a force $F(x)$ is the **area under the $F$–$x$ curve** between the initial and final "
      r"positions. Area **above** the $x$-axis is positive work; area **below** it is negative work.", r"W = \int_{x_i}^{x_f} F(x)\,dx",
      quick=r"Work = area under the $F$–$x$ graph; area below the axis counts negative.", c=["area-work"]),
    EX("va-ex1", r"**Example 5.5** A woman pushes a trunk on a rough platform with 100 N over 10 m. Then she tires, and her force falls "
                 r"**linearly** to 50 N over the next 10 m. Friction is 50 N throughout. Find the work done by each force over 20 m.", [
        "Plot both forces against displacement (graph below). Friction opposes the motion, so it is drawn on the negative side.",
        r"Woman's work = area of rectangle ABCD + area of trapezium CEID: $W_F = 100\times10 + \tfrac{1}{2}(100 + 50)\times10$.",
        r"$W_F = 1000 + 750 = 1750$ J.",
        r"Friction's work = area of rectangle AGHI: $W_f = (-50)\times20 = -1000$ J.",
        r"Net work = $1750 - 1000 = 750$ J, which by the WE theorem is the trunk's gain in kinetic energy.",
    ], c=["area-work"]),
    F("fig-trunk", "fx_graph", {"forces": [{"id": "F", "label": "F", "points": [[0, 100], [10, 100], [20, 50]], "color": "v"},
                                           {"id": "f", "label": "f", "points": [[0, -50], [20, -50]], "color": "a"}],
                                "x_max": 23, "y_max": 125, "y_min": -70, "x_ticks": [{"at": 10, "label": "10 m"}, {"at": 20, "label": "20 m"}],
                                "y_ticks": [100, 50, -50], "x_label": "x", "y_label": "Force (N)",
                                "vertices": [{"at": [0, 100], "text": "B"}, {"at": [10, 100], "text": "C"}, {"at": [20, 50], "text": "E"},
                                             {"at": [0, 0], "text": "A"}, {"at": [10, 0], "text": "D"}, {"at": [20, 0], "text": "I"},
                                             {"at": [0, -50], "text": "G"}, {"at": [20, -50], "text": "H"}]},
      "The woman's force F and friction f against displacement (Fig. 5.4). Change her push or the friction and read each area.",
      c=["area-work"],
      controls=[{"param": "forces.0.points.0.1", "paths": ["forces.0.points.0.1", "forces.0.points.1.1"], "label": "push at first", "min": 0, "max": 120, "step": 5, "unit": "N"},
                {"param": "forces.0.points.1.0", "label": "tires after", "min": 0, "max": 20, "step": 1, "unit": "m"},
                {"param": "forces.0.points.2.1", "label": "push at 20 m", "min": 0, "max": 120, "step": 5, "unit": "N"},
                {"param": "forces.1.points.0.1", "paths": ["forces.1.points.0.1", "forces.1.points.1.1"], "label": "friction", "min": -100, "max": 0, "step": 5, "unit": "N"}]),
    P("va-p1", r"Read the graph as areas: {{fig-trunk.f-F|the woman's force}} encloses a rectangle and a trapezium above the axis "
               r"(positive work), while {{fig-trunk.f-f|friction}} encloses a rectangle **below** the axis (negative work).", c=["area-work"]),
    T("va-t1", ["Shape under the graph", "Area"], [
        ["Rectangle (constant force)", r"$F\times\Delta x$"],
        ["Triangle (force rising or falling from zero)", r"$\tfrac{1}{2}\times\text{base}\times\text{height}$"],
        ["Trapezium (force changing linearly)", r"$\tfrac{1}{2}(F_1 + F_2)\times\Delta x$"],
    ], title="Areas you will need", quick=r"Rectangle $F\Delta x$; triangle $\tfrac{1}{2}bh$; trapezium $\tfrac{1}{2}(F_1 + F_2)\Delta x$.", c=["area-shapes"]),
    TRAP("va-tr1", r"At $x = 20$ m the woman's force is 50 N, **not zero**: her graph ends at E, above the axis. Do not close the "
                   r"trapezium down to zero force.", quick="Her force at 20 m is 50 N, not 0.", c=["area-work"]),
    CHK("va-chk", [
        ("A force rises linearly from 0 to 20 N over 4 m. The work done is:", ["80 J", "40 J", "20 J", "5 J"], 1,
         r"Triangle area: $\tfrac{1}{2}\times4\times20 = 40$ J."),
        ("On an F–x graph, area below the x-axis represents:", ["no work", "positive work", "negative work", "power"], 2,
         "F is negative there, so F dx is negative."),
    ], explain=("In Example 5.5, how do you get the woman's work from the graph?", [
        r"Her force is 100 N from 0 to 10 m: a rectangle of area $100\times10 = 1000$ J",
        "From 10 m to 20 m it falls linearly to 50 N: a trapezium",
        r"Trapezium area $= \tfrac{1}{2}(100 + 50)\times10 = 750$ J",
        r"Total $W = 1000 + 750 = 1750$ J"])),
]

vf_concepts = {
    "variable-force": con("vf-p1", "Variable force", "Cut the motion into small Δx where F is nearly constant."),
    "strip-sum": con("blk-fig-strips", "Strips under the curve", "ΔW = F(x)Δx for each thin rectangle."),
    "work-integral": con("vf-der", "Work as an integral", "W = ∫F(x)dx from xi to xf."),
    "area-work": con("va-d1", "Work = area under F–x", "Above the axis positive, below negative."),
    "area-shapes": con("va-t1", "Areas of simple shapes", "Rectangle, triangle, trapezium."),
}

NOTE_55 = note("5.5", "127d22b6-5453-47c5-a313-7af1d285152b", "Work done by a variable force", [
    sub("variable-force-graph", "eab8f52f-b5b2-4607-b77a-07dfc647e277", "Graphical representation of a variable force", vf_graph),
    sub("area-under-curve", "5d8bdad6-e679-4a32-8daa-47a38d3f4bc1", "Area under the force-displacement curve", vf_area),
], vf_concepts, [
    r"For a varying force, take small steps: $\Delta W = F(x)\,\Delta x$, a thin rectangle.",
    r"Add the rectangles and let $\Delta x \to 0$: $W = \int_{x_i}^{x_f} F(x)\,dx$.",
    r"Work = area under the $F$–$x$ graph; area below the $x$-axis is negative work.",
    r"Trunk: $W_F = 100\times10 + \tfrac{1}{2}(100 + 50)\times10 = 1750$ J; friction $W_f = -1000$ J.",
    r"Shapes: rectangle $F\Delta x$, triangle $\tfrac{1}{2}bh$, trapezium $\tfrac{1}{2}(F_1 + F_2)\Delta x$.",
])

# ============================================================== 5.6 WE theorem for a variable force
proof = [
    P("vp-p1", r"So far the work-energy theorem was proved only for a **constant** force. Calculus extends it to any force $F(x)$ in one "
               r"dimension: start from how fast the kinetic energy changes.", c=["we-variable"]),
    DER("vp-der", "Work-energy theorem for a variable force", r"a particle of mass $m$ moving along $x$ under a force $F(x)$",
        [(r"\frac{dK}{dt} = \frac{d}{dt}\left(\tfrac{1}{2}mv^2\right) = m\frac{dv}{dt}\,v", "differentiate the kinetic energy with respect to time"),
         (r"= F\,v", r"Newton's second law: $m\,dv/dt = F$"),
         (r"= F\,\frac{dx}{dt}", r"velocity $v = dx/dt$"),
         (r"dK = F\,dx", "multiply through by dt"),
         (r"\int_{K_i}^{K_f} dK = \int_{x_i}^{x_f} F\,dx", "integrate from the initial to the final position")],
        r"K_f - K_i = \int_{x_i}^{x_f} F\,dx = W", quick=r"$dK/dt = Fv \Rightarrow dK = F\,dx \Rightarrow K_f - K_i = W$.", c=["we-variable"]),
    HOOK("vp-hook", r"**Differentiate K, use Newton, swap v for dx/dt, integrate**: four moves give $K_f - K_i = W$."),
    CHK("vp-chk", [
        (r"In the proof, the step $m\dfrac{dv}{dt}v = Fv$ uses:", ["Newton's first law", "Newton's second law", "Newton's third law", "conservation of momentum"], 1,
         r"$m\,dv/dt$ is the net force $F$."),
        (r"$\dfrac{dK}{dt}$ for a particle equals:", [r"$F/v$", r"$Fv$", r"$F\,dt$", r"$\tfrac{1}{2}Fv$"], 1,
         r"$dK/dt = mv\,dv/dt = Fv$."),
    ]),
]

integral_form = [
    P("vn-p1", r"The work-energy theorem is an **integral form of Newton's second law**. Newton's law relates force and acceleration at "
               r"**each instant**; the theorem adds up (integrates) the force over the **path**.", c=["integral-form"]),
    T("vn-t1", ["", "Newton's second law", "Work-energy theorem"], [
        ["Form", r"$\mathbf{F} = m\mathbf{a}$ at each instant", r"$K_f - K_i = \int F\,dx$ over a path"],
        ["Vector or scalar", "**vector** (three equations)", "**scalar** (one equation)"],
        ["Information about time", "yes: acceleration at every instant", "**no**: time is integrated out"],
        ["Information about direction", "yes", "**no**: the scalar form loses it"],
        ["When it is handy", "forces known at every moment", "speeds at two positions, forces as functions of position"],
    ], title="Newton's law vs the work-energy theorem", quick="WE theorem: scalar, over a path, no time or direction information.",
       c=["integral-form"]),
    TRAP("vn-tr1", r"The work-energy theorem is **not independent** of Newton's second law; it is derived from it. It also does not "
                   r"give **how long** the motion takes.", quick="WE theorem comes from Newton's 2nd law; it gives no time information.",
         c=["integral-form"]),
    CHK("vn-chk", [
        ("Compared with Newton's second law, the work-energy theorem:", ["contains more information", "is a vector equation",
                                                                          "is a scalar relation without time information", "applies only to constant forces"], 2,
         "Integrating over the path removes time; the scalar form drops direction."),
        ("The work-energy theorem is best described as:", ["a consequence of Newton's third law", "an integral form of Newton's second law",
                                                            "unrelated to Newton's laws", "true only for conservative forces"], 1,
         "It comes from integrating F = m dv/dt over the displacement."),
    ]),
]

application = [
    P("va6-p1", r"The theorem shines when a force depends on **position**: integrate the force over the path to get the change in kinetic "
                r"energy directly, with no need to know the acceleration at each instant.", c=["retarding-example"]),
    EX("va6-ex1", r"**Example 5.6** A block of mass $m = 1$ kg moves on a horizontal surface at $v_i = 2$ m s$^{-1}$ and enters a rough "
                  r"patch from $x = 0.10$ m to $x = 2.01$ m. There the retarding force is $F_r = -k/x$ with $k = 0.5$ J (zero outside "
                  r"the patch). Find the final kinetic energy and speed.", [
        r"WE theorem: $K_f = K_i + \int_{0.1}^{2.01}\left(-\dfrac{k}{x}\right)dx = \tfrac{1}{2}mv_i^2 - k\,\ln x\,\Big|_{0.1}^{2.01}$.",
        r"$K_i = \tfrac{1}{2}\times1\times2^2 = 2$ J and $k\ln(2.01/0.1) = 0.5\ln 20.1 \approx 0.5\times3 = 1.5$ J.",
        r"$K_f = 2 - 1.5 = 0.5$ J.",
        r"$v_f = \sqrt{2K_f/m} = \sqrt{2\times0.5/1} = 1$ m s$^{-1}$.",
    ], c=["retarding-example"]),
    F("fig-retard", "force_area", {"fn": "-0.5/x", "x_max": 2.3, "y_max": 0.6, "y_min": -5.5, "xi": 0.1, "xf": 2.01, "strips": 0, "ticks": True, "unit": "J",
                                   "x_label": "x (m)", "y_label": "F (N)"},
      r"The retarding force $F_r = -0.5/x$ over the rough patch. The shaded area, below the axis, is the negative work $-1.5$ J.",
      c=["retarding-example"], controls=["xi", "xf", "strips"]),
    P("va6-p2", r"The {{fig-retard.area|shaded area}} lies **below** the axis, so the work is negative and the kinetic energy falls "
                r"from 2 J to 0.5 J. Most of it is lost near {{fig-retard.xi|the start of the patch}}, where $|F_r|$ is largest.",
      c=["retarding-example"]),
    TRAP("va6-tr1", r"$\ln$ is the **natural** logarithm (base $e$): $\ln X = 2.303\log_{10}X$. Using $\log_{10}$ directly gives the wrong answer.",
         quick=r"$\ln X = 2.303\log_{10}X$.", c=["retarding-example"]),
    CHK("va6-chk", [
        (r"$\int \dfrac{dx}{x}$ equals:", [r"$\ln x$", r"$x^2/2$", r"$-1/x^2$", r"$\log_{10}x$"], 0, "The integral of 1/x is the natural logarithm."),
        ("In Example 5.6, the kinetic energy after the patch is:", ["2 J", "1.5 J", "0.5 J", "0 J"], 2, r"$2 - 0.5\ln 20.1 \approx 2 - 1.5 = 0.5$ J."),
    ], explain=("Why is the work-energy theorem convenient in Example 5.6?", [
        r"The retarding force depends on position, $F = -k/x$",
        "Newton's law would need the acceleration at every instant",
        r"The WE theorem only needs $\int F\,dx$ over the patch",
        r"$K_f = K_i + \int F\,dx$ gives the final energy directly: 0.5 J, so $v = 1$ m/s"])),
]

wev_concepts = {
    "we-variable": con("vp-der", "WE theorem for a variable force", "dK = F dx integrated gives Kf − Ki = ∫F dx."),
    "integral-form": con("vn-t1", "Integral form of Newton's second law", "Scalar, over a path; no time or direction information."),
    "retarding-example": con("va6-ex1", "Position-dependent retarding force", "Kf = Ki − k ln(xf/xi)."),
}

NOTE_56 = note("5.6", "0abf4d86-b44b-4d05-bc04-836f6338d9ad", "The work-energy theorem for a variable force", [
    sub("we-proof", "1fb9d583-8f74-4802-85d9-d83834464b4e", "Proof of the work-energy theorem using integration", proof),
    sub("integral-newton", "43795903-c19e-4b4b-8fe1-d38f6e9a337d", "Integral form of Newton's second law", integral_form),
    sub("retarding-force", "9649a389-9e62-463d-bc9b-1b5e7802d1c5", "Application to a position-dependent retarding force", application),
], wev_concepts, [
    r"$\dfrac{dK}{dt} = m\dfrac{dv}{dt}v = Fv = F\dfrac{dx}{dt}$, so $dK = F\,dx$.",
    r"Integrating: $K_f - K_i = \int_{x_i}^{x_f} F\,dx = W$, for any force $F(x)$.",
    "The WE theorem is the integral form of Newton's second law: scalar, over a path, no time information.",
    r"Example 5.6: $K_f = 2 - 0.5\ln 20.1 = 0.5$ J, so $v_f = 1$ m s$^{-1}$.",
    r"$\ln X = 2.303\log_{10}X$: use the natural logarithm.",
])
