from build import *

# ============================================================== 8.6 Applications of elastic behaviour of materials
crane = [
    P("cr-p1", r"All engineering designs need precise knowledge of elastic behaviour: the columns, beams and supports of a building depend on the "
               r"**strength of the materials** used. Why do bridge beams have an **I** cross-section? Why does a heap of sand or a hill take a pyramidal shape? "
               r"Structural engineering answers such questions with the ideas of this chapter.", c=["design"]),
    P("cr-p2", r"A **crane** lifts loads on a thick metal rope pulled up by pulleys and motors. Suppose it must lift **10 tonnes** (1 metric ton = 1000 kg). "
               r"The rope must **not be deformed permanently**, so the stress must stay **below the elastic limit**: for mild steel the yield strength "
               r"is about $\sigma_y = 300\times10^6$ N m$^{-2}$ (Table 8.1).", c=["rope-design"]),
    FX("cr-fx", "Smallest safe cross-section", r"A \geq \frac{W}{\sigma_y} = \frac{Mg}{\sigma_y}\qquad(8.15)",
       quick=r"$A \geq Mg/\sigma_y$: the stress must stay below the yield strength.",
       where=[["W = Mg", "the load (N)"], [r"\sigma_y", "yield strength of the rope's material"]], c=["rope-design"]),
    F("crane", "hanging_wires", {"wires": [{"L": 10, "d_mm": 20.5, "material": "steel", "name": "steel rope", "m": 10000}], "yield_MPa": 300},
      "A steel rope holding 10 tonnes. Play to hang the load; move the diameter and the mass, and watch the stress against the yield strength.",
      c=["rope-design"]),
    EX("cr-ex1", r"How thick must the crane's steel rope be to lift $10^4$ kg without permanent deformation? ($\sigma_y = 300\times10^6$ N m$^{-2}$)",
       [r"$A \geq \dfrac{Mg}{\sigma_y} = \dfrac{(10^4)(9.8)}{300\times10^6} = 3.3\times10^{-4}$ m$^2$.",
        r"For a round rope, $\pi r^2 = 3.3\times10^{-4}$ gives $r \approx 1$ cm.",
        r"A large **margin of safety** (about a factor of ten in the load) is usual, so a rope of radius about **3 cm** is recommended "
        r"(ten times the area means $\sqrt{10}\approx3$ times the radius)."], c=["rope-design", "safety"]),
    P("cr-p3", r"Move the diameter: below about 20 mm {{crane.yield|the stress passes the yield strength}} and the rope would stretch for good; "
               r"{{crane.tension-1|the tension}} is the same $Mg$ whatever the thickness, only the stress changes.", c=["rope-design"]),
    P("cr-p4", r"A single wire 3 cm in radius would practically be a **rigid rod**. Ropes are therefore made of **many thin wires braided together**, "
               r"like a pigtail, for **ease of manufacture, flexibility and strength**.", c=["safety"]),
    TRAP("cr-tr1", r"The safety factor of ten is in the **load**, so the area goes up ten times and the radius only $\sqrt{10}\approx3.2$ times: "
                   r"1 cm becomes about 3 cm, not 10 cm.", "10× load margin → 10× area → ≈3× radius.", c=["safety"]),
    CHK("cr-chk", [
        ("A rope's cross-section is chosen so that the stress stays below its:", ["density", "yield strength", "Young's modulus", "Poisson's ratio"], 1,
         "Above the yield strength the rope is permanently deformed."),
        ("To carry four times the load at the same stress, a rope's radius must be multiplied by:", ["4", "2", "16", r"$\sqrt2$"], 1,
         r"Area $\propto$ load, so $r \propto \sqrt{\text{load}}$: $\sqrt4 = 2$."),
    ]),
]

beams = [
    P("bm-p1", r"A **bridge** must carry its traffic, the force of the wind and its own weight; **buildings** use beams and columns. In both, the **bending "
               r"of a beam under a load** is of prime importance: the beam must not bend too much or break.", c=["beam"]),
    F("beam", "beam_bending", {"W": 500, "l": 1.0, "b": 0.04, "d": 0.02, "material": "steel", "choose": ["material", "flip"]},
      "Fig. 8.6: a bar supported near its ends and loaded at the centre. Play to hang the load. Move W, the depth, the span and the breadth; tap “stand it on edge” to turn the same bar round.",
      c=["beam"]),
    FX("bm-fx", "Sag of a beam loaded at the centre", r"\delta = \frac{W\,l^3}{4\,b\,d^3\,Y}\qquad(8.16)",
       quick=r"$\delta = Wl^3/(4bd^3Y)$: sag falls as $d^3$, only as $b$.",
       where=[["W", "load at the centre"], ["l", "length (span) between the supports"], ["b", "breadth"], ["d", "depth"], ["Y", "Young's modulus"]],
       note="It can be derived with what you know and a little calculus.", c=["beam"]),
    P("bm-p2", r"To reduce {{beam.sag|the sag $\delta$}} for a given load: use a material with a **large $Y$**; keep {{beam.span|the span $l$}} short "
               r"($\delta \propto l^3$); and increase {{beam.depth|the depth $d$}} rather than the breadth, since $\delta \propto d^{-3}$ but only $b^{-1}$. "
               r"Tap **stand it on edge**: {{beam.section|the same bar}} with $b$ and $d$ swapped sags **four times less** here.",
      c=["beam", "depth"]),
    EX("bm-ex1", r"A bar 4 cm wide and 2 cm deep sags by $\delta$ under a centre load. By how much does it sag if it is turned so that it is 2 cm wide and 4 cm deep?",
       [r"$\delta \propto \dfrac{1}{bd^3}$: flat, $bd^3 = 4\times2^3 = 32$; on edge, $bd^3 = 2\times4^3 = 128$.",
        r"The sag becomes $\delta\times32/128 = \delta/4$. Same material, same amount of steel, a quarter of the bending."], c=["depth"]),
    F("bk", "beam_section", {"shape": "thin"},
      "Fig. 8.7(b): a deep, thin bar. Play: the load on top grows; past a critical load the bar suddenly bows out sideways: it buckles.",
      c=["buckling"]),
    P("bm-p3", r"Depth is not free: a **deep, thin bar** may bend sideways unless {{bk.load|the load}} is exactly in the right place (hard to arrange on a bridge "
               r"with moving traffic). The bar {{bk.buckled|bows out}}: this is **buckling**.", c=["buckling"]),
    F("isec", "beam_section", {"shape": "i_section", "b": 10, "d": 20, "web": 1.5, "flange": 2, "meter": True, "choose": ["shape"]},
      "Fig. 8.7(c): the I-section, against a solid block of the same breadth and depth. Tap solid bar / I-section and move b and d.",
      c=["i-section"]),
    P("bm-p4", r"The common compromise is the **I-section**: wide flanges give a **large load-bearing surface**, and the depth prevents bending. "
               r"With most of the material far from the middle it keeps {{isec.stiffness|most of the stiffness}} of a solid block for "
               r"{{isec.weight|a fraction of its weight}}, so it **reduces the weight without sacrificing strength, and so the cost**. "
               r"Railway tracks and girders use it.", c=["i-section"]),
    T("bm-t1", ["Change", "Effect on the sag δ"], [
        ["Double the load W", "δ doubles"], ["Double the span l", "δ × 8"], ["Double the breadth b", "δ ÷ 2"], ["Double the depth d", "δ ÷ 8"],
        ["Steel (200 GPa) instead of aluminium (70 GPa)", "δ ÷ 2.9"]], title="How the sag of a beam responds",
      quick="Depth and span enter cubed; breadth and Y only to the first power.", c=["beam", "depth"]),
    CHK("bm-chk", [
        ("To reduce the sag of a beam most effectively for a given amount of material, one should increase its:", ["breadth", "depth", "length", "load"], 1,
         r"$\delta \propto d^{-3}$."),
        ("If the span of a centrally loaded beam is halved, its sag becomes:", ["half", "one quarter", "one eighth", "double"], 2, r"$\delta \propto l^3$."),
    ]),
]

pillars = [
    F("pil", "pillar", {"ends": "compare", "W": 500, "D": 0.5},
      "Fig. 8.8: a pillar with rounded ends and one with distributed ends, under the same load. Play to load them; the bars show the stress where each meets the floor.",
      c=["pillars"]),
    P("pl-p1", r"Pillars and columns are common in buildings and bridges. A pillar with {{pil.ends|rounded ends}} supports **less load** than one with "
               r"**distributed (spread-out) ends**. A rounded end meets the floor over {{pil.contact|a small patch}}, so the same load produces a "
               r"far larger stress there; flared ends spread {{pil.stress|the floor's push}} over a large area.", c=["pillars"]),
    P("pl-p2", r"The precise design of a bridge or building must also take into account the **conditions under which it will function, the cost over a long "
               r"period, and the reliability of the available material**.", c=["pillars"]),
    EX("pl-ex1", r"In the figure, the shaft is 0.5 m across; a rounded end touches over a patch 0.15 m across and a distributed end over 1.0 m. Compare the stresses at the ends under 500 kN.",
       [r"Rounded: $A = \pi(0.075)^2 = 1.77\times10^{-2}$ m$^2$, stress $= 5\times10^5/1.77\times10^{-2} \approx 2.8\times10^7$ Pa.",
        r"Distributed: $A = \pi(0.5)^2 = 0.785$ m$^2$, stress $\approx 6.4\times10^5$ Pa.",
        r"About **44 times** less stress under the distributed end: it can carry far more load before the material fails."], c=["pillars"]),
    CHK("pl-chk", [
        ("A pillar with distributed ends supports more load than one with rounded ends because:", ["it is heavier", "its ends spread the load over a larger area",
                                                                                                     "it has a larger Young's modulus", "it is shorter"], 1,
         "Larger bearing area, smaller stress."),
        ("At the same load, halving the bearing area at a pillar's end makes the stress there:", ["half", "the same", "double", "four times"], 2,
         "Stress = F/A."),
    ]),
]

mountain = [
    P("mt-p1", r"Why is the highest mountain on Earth only about 10 km high? The **elastic properties of rock** give the answer. A mountain's base is not under "
               r"uniform compression; it suffers a **shearing stress** under which rock can **flow**. The stress from all the material above must stay below "
               r"the **critical shearing stress** of the rock.", c=["mountain"]),
    F("mt", "mountain", {"sigma": 3, "rho": 3000},
      "Play: the mountain grows until the stress at its base, hρg, reaches the elastic limit of rock. Move the rock's elastic limit and density.",
      c=["mountain"]),
    DER("mt-der", "The highest a mountain can be", r"a mountain of height $h$ and density $\rho$; the sides are free, so the shear at the base is about $h\rho g$",
        [(r"\frac{F}{A} = h\rho g", "weight per unit area at the base"),
         (r"h\rho g = 30\times10^{7}\ \text{N m}^{-2}", "set equal to the elastic limit of a typical rock"),
         (r"h = \frac{30\times10^{7}}{(3\times10^{3})(10)}", r"with $\rho = 3\times10^3$ kg m$^{-3}$, $g = 10$ m s$^{-2}$")],
        r"h_{\max} = 10^4\ \text{m} = 10\ \text{km}", quick=r"$h_{\max} = \sigma/(\rho g) \approx 10$ km.", c=["mountain"]),
    P("mt-p2", r"As {{mt.mountain|the mountain}} grows, {{mt.stress|the stress at its base}} rises in proportion; at {{mt.limit|about 10 km}} it reaches "
               r"the elastic limit and {{mt.base|the base}} starts to flow. That is a little above {{mt.everest|Mt. Everest}} (8.85 km).",
      c=["mountain"]),
    TRAP("mt-tr1", r"This is **not** a case of pressure or bulk compression: the material at the bottom is pushed down from above while the sides are free, "
                   r"so there is a **shear** component, approximately $h\rho g$ itself.", "Base of a mountain: shear, not hydraulic compression.",
         c=["mountain"]),
    CHK("mt-chk", [
        ("The stress at the base of a mountain of height h and density ρ is about:", [r"$h\rho g$", r"$h/\rho g$", r"$\rho g/h$", r"$h\rho$"], 0,
         "Weight of the column per unit area."),
        ("On a planet with half Earth's g (same rock), the highest possible mountain would be about:", ["5 km", "10 km", "20 km", "40 km"], 2,
         r"$h_{\max} = \sigma/(\rho g) \propto 1/g$."),
    ]),
]

NOTE_86 = note("8.6", "b9627274-411e-4ac6-9e35-99077ff57c52", "Applications of elastic behaviour of materials", [
    sub("crane", "e8e95d82-26c8-44a1-9f65-2172a756d999", "Yield Strength, Cable Design, and Safety Factors", crane),
    sub("beams", "1a91b2e6-6e9c-46c0-813b-6e043cda2972", "Beam Deflection, Buckling, and I-Sections", beams),
    sub("pillars", "f92801be-991c-48ac-8112-79d25783e41d", "Columns and Structural Load Distribution", pillars),
    sub("mountain", "ffd81ae2-f4f3-45a1-a4ad-a1419b9ae8d2", "Mountain Height and Shearing Strength of Rock", mountain),
], {
    "design": con("cr-p1", "Elasticity in design", "Columns, beams, supports, I-sections."),
    "rope-design": con("cr-fx", "Crane rope", "A ≥ Mg/σ_y: r ≈ 1 cm for 10 t."),
    "safety": con("cr-ex1", "Safety margin", "×10 in load → r ≈ 3 cm; braided wires."),
    "beam": con("bm-fx", "Beam sag", "δ = Wl³/(4bd³Y)."),
    "depth": con("bm-ex1", "Depth beats breadth", "On edge: sag ÷ 4 for b = 2d."),
    "buckling": con("bm-p3", "Buckling", "A deep thin bar bows sideways."),
    "i-section": con("bm-p4", "I-section", "Load-bearing flanges, depth, less weight."),
    "pillars": con("pl-p1", "Pillars", "Distributed ends carry more load."),
    "mountain": con("mt-der", "Mountain height", "h_max = σ/(ρg) ≈ 10 km."),
}, [
    r"Crane rope: $A \geq Mg/\sigma_y$ ($3.3\times10^{-4}$ m$^2$, $r \approx 1$ cm for 10 t); with a safety margin $r \approx 3$ cm; braided wires.",
    r"Beam: $\delta = \dfrac{Wl^3}{4bd^3Y}$; depth matters most ($d^3$), then span ($l^3$).",
    "Deep thin bars buckle; the I-section gives depth and flanges with less weight.",
    "Pillars with distributed ends carry more load than rounded ones.",
    r"Mountains: $h\rho g \leq$ elastic limit of rock, so $h_{\max} \approx 10$ km.",
])
