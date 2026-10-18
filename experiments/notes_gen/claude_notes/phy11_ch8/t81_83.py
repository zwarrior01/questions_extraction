from build import *

# ============================================================== 8.1 Introduction
elastic_plastic = [
    HOOK("ep-hook", r"Even a steel bar is not perfectly rigid. Pull hard enough and it stretches; let go and it comes back. "
                    r"Press a lump of putty and it stays dented. This chapter is about the difference."),
    P("ep-p1", r"In rotation (Chapter 6) we treated bodies as **rigid**: a definite shape and size that never change. Real bodies can be "
               r"**stretched, compressed and bent**. Even an appreciably rigid steel bar deforms when a large enough force acts on it, "
               r"so **solid bodies are not perfectly rigid**.", c=["not-rigid"]),
    F("ep", "elastic_plastic", {"kind": "compare"},
      "Press Play: the spring is pulled and the putty pressed, then both are let go. The spring returns to its natural length; the putty keeps its dent.",
      c=["elasticity", "plasticity"]),
    P("ep-p2", r"Pull {{ep.spring|the helical spring}} gently and it lengthens slightly; let go and it regains {{ep.original|its natural length}}. "
               r"Press {{ep.putty|the putty}} and remove {{ep.force|the force}}: it has **no tendency** to regain its old shape.",
      c=["elasticity", "plasticity"]),
    D("ep-d1", "Elasticity", r"The property of a body by virtue of which it **tends to regain its original size and shape when the applied force is removed**. "
                             r"The deformation is called **elastic deformation**.", quick="Elasticity: regains size and shape when the force is removed.",
      c=["elasticity"]),
    D("ep-d2", "Plasticity", r"The property of a substance that has **no tendency to regain its previous shape**: it is **permanently deformed**. "
                             r"Such substances are called **plastic**; putty and mud are close to **ideal plastics**.",
      quick="Plasticity: permanently deformed; putty and mud are near-ideal plastics.", c=["plasticity"]),
    F("lat", "elastic_plastic", {"kind": "lattice"},
      "A solid pictured as atoms joined by spring-like bonds. Play: the right-hand column is pulled, every bond stretches and pulls back; let go and the atoms return.",
      c=["restoring-origin"]),
    P("ep-p3", r"Why does a solid spring back? Picture its {{lat.atoms|atoms}} held in place by {{lat.bonds|bonds that behave like springs}}. "
               r"{{lat.force|Pulling}} stretches every bond a little, and the stretched bonds {{lat.restoring|pull the atoms back}}. "
               r"These internal pulls are the **restoring forces** of Section 8.2; when the outside force goes, they restore the shape.",
      c=["restoring-origin"]),
    TRAP("ep-tr1", r"In everyday speech a material that stretches a lot is “more elastic”. In physics it is the other way round: a material that "
                   r"**stretches less for the same load is more elastic** (it has a larger modulus, Section 8.5). **Steel is more elastic than rubber.**",
         "More elastic = deforms less for the same load: steel is more elastic than rubber.", c=["elasticity"]),
    CHK("ep-chk", [
        ("A lump of wet clay is pressed and keeps the finger mark. This shows:", ["elasticity", "plasticity", "rigidity", "fluid pressure"], 1,
         "No tendency to regain the shape: plastic (permanent) deformation."),
        ("Which is more elastic in the physics sense?", ["rubber, because it stretches more", "steel, because it stretches less for the same load",
                                                         "both are equally elastic", "neither: only springs are elastic"], 1,
         "A material that deforms less for a given load is more elastic; steel's modulus is far larger than rubber's."),
    ]),
]

engineering = [
    P("en-p1", r"The elastic behaviour of materials matters in **engineering design**. To design a building one needs the elastic properties of "
               r"steel and concrete; the same is true of bridges, automobiles and ropeways.", c=["engineering"]),
    L("en-l1", [
        r"Can we make an **aeroplane** that is very light but strong enough? (strength and Young's modulus, 8.4 and 8.5)",
        r"Can we make an **artificial limb** that is lighter but stronger? (stiffness against weight, 8.5)",
        r"Why does a **railway track** (and a girder) have an **I** shape? (bending and buckling, 8.6)",
        r"Why is **glass brittle** while **brass** is not? (how far apart the ultimate strength and fracture points are, 8.4)",
    ], title="Questions this chapter answers", c=["engineering"]),
    P("en-p2", r"The answers begin with how **simple loads** (a pull, a push, a sideways force, an all-round pressure) deform different solids. "
               r"Each of these gets its own measure of deformation (**strain**), its own measure of the force (**stress**) and its own "
               r"**modulus** in the sections that follow.", c=["engineering"]),
    TIP("en-tip", r"Keep three words apart from the start: **stiffness** (how little it deforms: the modulus), **strength** (the stress at which "
                  r"it yields or breaks) and **ductility** (how much it stretches plastically before breaking)."),
    CHK("en-chk", [
        ("Knowledge of the elastic properties of steel and concrete is essential mainly for:", ["choosing their colours", "designing buildings and bridges",
                                                                                               "measuring their temperature", "finding their density"], 1,
         "Structural design needs to know how much members deform and when they fail."),
        ("A material that shows almost no plastic stretching before it breaks is called:", ["ductile", "brittle", "elastic", "an elastomer"], 1,
         "Brittle: ultimate strength and fracture points close together (8.4)."),
    ]),
]

NOTE_81 = note("8.1", "76066032-bb2b-4efb-ba70-af6d32c5a8f8", "Introduction", [
    sub("elastic-plastic", "fd9ccb4d-1657-4e23-ba4e-47bcee94cf4e", "Elastic and Plastic Deformation", elastic_plastic),
    sub("engineering", "7fe28eda-a702-44f0-a44b-01787ff37c7d", "Importance of Elastic Properties in Engineering", engineering),
], {
    "not-rigid": con("ep-p1", "Solids are not perfectly rigid", "A large enough force deforms even a steel bar."),
    "elasticity": con("ep-d1", "Elasticity", "Regains size and shape when the force is removed."),
    "plasticity": con("ep-d2", "Plasticity", "Permanently deformed; putty and mud are near-ideal plastics."),
    "restoring-origin": con("ep-p3", "Why solids spring back", "Bonds act like springs and pull the atoms back."),
    "engineering": con("en-p1", "Elasticity in design", "Buildings, bridges, aeroplanes, limbs, I-shaped rails."),
}, [
    "Real solids deform; none is perfectly rigid.",
    "Elastic behaviour decides the design of buildings, bridges, aeroplanes and artificial limbs.",
    "Elastic: regains shape when the force is removed. Plastic: permanently deformed (putty, mud).",
    "More elastic = deforms less for the same load (steel > rubber).",
    "Atoms joined by spring-like bonds give the restoring force.",
])

# ============================================================== 8.2 Stress and strain
stress = [
    P("st-p1", r"When forces act on a body that **stays in static equilibrium**, the body is deformed a little (how much depends on the material and "
               r"the size of the force). Inside it, **restoring forces** develop that are **equal in magnitude and opposite** to the applied force, "
               r"just as stretched bonds pull back in Section 8.1.", c=["restoring-force"]),
    F("sb", "stress_body", {"kind": "tension", "F": 1e5, "d_mm": 20, "L": 1, "material": "steel", "atoms": True, "choose": ["kind"]},
      "A rod pulled by two equal and opposite forces. Play: the load goes on, the bonds inside stretch and pull back, then the load comes off and the rod springs back. "
      "Tap stretch, squeeze, shear or all round to see the other kinds of stress.",
      c=["restoring-force", "stress"]),
    P("st-p2", r"Watch {{sb.force|the applied forces}} grow: {{sb.body|the rod}} lengthens and {{sb.atoms|the bonds inside}} stretch. "
               r"Their {{sb.restoring|pull back}} is the restoring force. The **restoring force per unit area** is the stress.",
      c=["restoring-force", "stress"]),
    D("st-d1", "Stress", r"The **restoring force per unit area**. If a force $F$ acts normal to a cross-section of area $A$, the magnitude of the stress is $F/A$.",
      latex=r"\text{stress} = \frac{F}{A}", quick="Stress = restoring force per unit area = F/A.", c=["stress"]),
    FX("st-fx", "Stress", r"\text{stress} = \frac{F}{A}\qquad(8.1)",
       quick=r"Stress $= F/A$; SI unit N m$^{-2}$ = pascal (Pa); $[ML^{-1}T^{-2}]$.",
       where=[["F", "force acting on the area (N)"], ["A", "area over which it acts (m$^2$)"]],
       note=r"SI unit N m$^{-2}$, the **pascal (Pa)**; dimensional formula $[ML^{-1}T^{-2}]$, the same as pressure.", c=["stress"]),
    T("st-t1", ["Kind of stress", "How the forces act", "What changes", "Strain"], [
        ["Tensile or compressive (longitudinal)", "Two equal, opposite forces **normal** to the cross-section", "Length", r"$\Delta L/L$"],
        ["Tangential (shearing)", "Two equal, opposite forces **parallel** to the faces", "Shape", r"$\Delta x/L = \tan\theta$"],
        ["Hydraulic", "Fluid pressure **normal to the surface everywhere**", "Volume (not shape)", r"$\Delta V/V$"],
    ], title="Three ways a solid changes its dimensions (Fig. 8.1)", quick="Longitudinal (length), shearing (shape), hydraulic (volume).",
      c=["three-kinds"]),
    TRAP("st-tr1", r"A wire hanging from the ceiling with a weight $F$ at its end is pulled by $F$ at **both** ends (the ceiling pulls up with $F$). "
                   r"The tension at any cross-section is still $F$, **not $2F$**, so the tensile stress is $F/A$.",
         "A wire pulled by F at each end has tension F, not 2F: stress = F/A.", c=["stress"]),
    TRAP("st-tr2", r"Stress has the units of pressure, but **stress is not a vector**: no single direction can be assigned to it. "
                   r"The force on the material on one side of a chosen section does have a direction.",
         "Stress is not a vector, although force is.", c=["stress"]),
    CHK("st-chk", [
        ("The dimensional formula of stress is:", [r"$[MLT^{-2}]$", r"$[ML^{-1}T^{-2}]$", r"$[ML^{2}T^{-2}]$", r"$[M^0L^0T^0]$"], 1,
         r"Force per area: $[MLT^{-2}]/[L^2] = [ML^{-1}T^{-2}]$, the same as pressure."),
        ("The same force acts on a wire whose diameter is then doubled. The stress becomes:", ["double", "half", "one quarter", "four times"], 2,
         r"Area $\propto d^2$ grows four times, so $F/A$ falls to a quarter."),
    ]),
]

longitudinal = [
    F("fl", "stress_body", {"kind": "tension", "F": 1e5, "d_mm": 20, "L": 1, "material": "steel"},
      "Fig. 8.1(a): a cylinder stretched by two equal forces normal to its cross-section. Play to put the load on and take it off; move the force, diameter and length.",
      c=["longitudinal-stress", "longitudinal-strain"]),
    P("lo-p1", r"In Fig. 8.1(a) {{fl.force|two equal forces}} act **normal to the cross-sectional area**. The restoring force per unit area is the "
               r"**tensile stress**; if the forces push inwards and the cylinder is compressed, it is the **compressive stress**. Either way "
               r"{{fl.body|the cylinder}} changes length compared with {{fl.original|its length before}}.", c=["longitudinal-stress"]),
    D("lo-d1", "Longitudinal stress", r"**Tensile stress** (stretching) or **compressive stress** (compressing), both together called longitudinal stress: "
                                      r"the restoring force per unit area when the deforming forces are normal to the cross-section.",
      quick="Tensile or compressive stress = longitudinal stress.", c=["longitudinal-stress"]),
    FX("lo-fx", "Longitudinal strain", r"\text{longitudinal strain} = \frac{\Delta L}{L}\qquad(8.2)",
       quick=r"Longitudinal strain $= \Delta L/L$, no units.",
       where=[[r"\Delta L", "change in length"], ["L", "original length"]],
       note="A ratio of two lengths: no units and no dimensions.", c=["longitudinal-strain"]),
    P("lo-p2", r"Try the sliders. A larger force or a thinner rod gives a larger stress and {{fl.strain-mark|a larger $\Delta L$}}. "
               r"Doubling the **length** $L$ doubles $\Delta L$ but leaves the **strain** $\Delta L/L$ unchanged: strain describes the material's response "
               r"to the stress, not the size of the rod.", c=["longitudinal-strain"]),
    EX("lo-ex1", r"A wire 2.0 m long stretches by 1.0 mm when loaded. Find the longitudinal strain.",
       [r"$\Delta L/L = (1.0\times10^{-3}\ \text{m})/(2.0\ \text{m}) = 5.0\times10^{-4}$.",
        r"As a percentage: $0.05\%$. Real strains in metals are this small; the figure magnifies them."], c=["longitudinal-strain"]),
    TRAP("lo-tr1", r"Strain has **no unit**. Writing “strain = 0.002 m” is wrong; it is $0.002$ (or $0.2\%$).",
         "Strain is a pure number.", c=["longitudinal-strain"]),
    CHK("lo-chk", [
        ("A 1 m wire stretches by 1 mm. Its longitudinal strain is:", ["1", "0.1", "0.001", "1000"], 2, r"$\Delta L/L = 10^{-3}/1 = 0.001$."),
        ("Two wires of the same material and thickness carry the same load; one is twice as long. Compared with the short one, the long wire has:",
         ["the same strain and twice the extension", "twice the strain and the same extension", "half the strain", "the same extension"], 0,
         r"Same stress, so same strain; $\Delta L = (\text{strain})L$ doubles with $L$."),
    ]),
]

shear = [
    F("fs", "stress_body", {"kind": "shear", "F": 2e5, "A": 0.01, "L": 0.3, "material": "aluminium", "atoms": True},
      r"Fig. 8.1(b): equal and opposite forces parallel to the top and bottom faces. Play: the top slides over by $\Delta x$, the cylinder tilts through $\theta$, and the bonds inside are sheared.",
      c=["shear-stress", "shear-strain"]),
    P("sh-p1", r"Now {{fs.force|the two equal and opposite forces}} act **parallel** to the cross-sectional area. The opposite faces are displaced "
               r"relative to each other by {{fs.strain-mark|$\Delta x$}}, and the cylinder turns through {{fs.angle|the angle $\theta$}} from "
               r"{{fs.original|its original position}}. The restoring force per unit area is the **tangential** or **shearing stress**.",
      c=["shear-stress"]),
    FX("sh-fx", "Shearing strain", r"\text{shearing strain} = \frac{\Delta x}{L} = \tan\theta \approx \theta\qquad(8.3,\ 8.4)",
       quick=r"Shearing strain $= \Delta x/L = \tan\theta \approx \theta$ ($\theta$ in radians).",
       where=[[r"\Delta x", "relative displacement of the opposite faces"], ["L", "distance between those faces (the height)"],
              [r"\theta", "angle turned from the vertical, in radians"]],
       note=r"$\theta$ is usually tiny, so $\tan\theta \approx \theta$: even at $\theta = 10°$ they differ by only about 1%.", c=["shear-strain"]),
    F("fbk", "stress_body", {"kind": "book", "F": 50, "A": 0.03, "L": 0.04, "modulus": 0.01},
      r"Fig. 8.1(c): a book pressed with the hand and pushed sideways: its pages slide over one another and its cover tilts through $\theta$. "
      "(The book's text calls this Fig. 8.2(c); it is Fig. 8.1(c).)", c=["shear-strain"]),
    P("sh-p2", r"A book shows shear well: the hand pushes {{fbk.force|the top cover sideways}}, {{fbk.body|the pages}} slide over one another and the "
               r"cover turns through {{fbk.angle|$\theta$}}; {{fbk.strain-mark|$\Delta x$}} is how far the top moves.", c=["shear-strain"]),
    TRAP("sh-tr1", r"Shear changes the **shape** (a rectangle becomes a parallelogram) but **not the volume**. Hydraulic stress does the opposite.",
         "Shear: shape changes, volume does not.", c=["shear-strain"]),
    TRAP("sh-tr2", r"Use $\theta$ in **radians** in $\theta = \Delta x/L$. A shear of 0.5 mm over a height of 5 cm is $\theta = 0.01$ rad, not 0.01°.",
         r"$\theta$ in radians.", c=["shear-strain"]),
    CHK("sh-chk", [
        ("Shearing stress is produced by forces that act:", ["normal to the surface", "parallel to the surface", "uniformly from all sides",
                                                             "along the length, outwards"], 1, "Tangential forces, parallel to the faces, shear a body."),
        ("The top of a 10 cm tall block moves sideways by 1 mm relative to its base. The shearing strain is:", ["0.1", "0.01", "1", r"$10^{-4}$"], 1,
         r"$\Delta x/L = 1\ \text{mm}/100\ \text{mm} = 0.01$ (= $\theta$ in radians)."),
    ]),
]

hydraulic = [
    F("fh", "stress_body", {"kind": "hydraulic", "p": 100, "material": "glass", "atoms": True, "choose": ["material"]},
      "Fig. 8.1(d): a solid in a fluid under high pressure, pressed normally at every point. Play: the volume shrinks, the shape does not change. Tap a material.",
      c=["hydraulic-stress", "volume-strain"]),
    P("hy-p1", r"A solid sphere placed in a fluid under high pressure is **compressed uniformly on all sides**: {{fh.force|the fluid's force}} acts "
               r"**perpendicular to the surface at every point**. The body is under **hydraulic compression**: {{fh.body|its volume decreases}} "
               r"below {{fh.original|its volume before}} **without any change of geometrical shape**.", c=["hydraulic-stress"]),
    D("hy-d1", "Hydraulic stress", r"The internal restoring force per unit area of a body compressed by a fluid; **in magnitude it equals the hydraulic pressure** "
                                   r"(the applied force per unit area). The body restores its size and shape when taken out of the fluid.",
      quick="Hydraulic stress = hydraulic pressure in magnitude.", c=["hydraulic-stress"]),
    FX("hy-fx", "Volume strain", r"\text{volume strain} = \frac{\Delta V}{V}\qquad(8.5)",
       quick=r"Volume strain $= \Delta V/V$, no units.",
       where=[[r"\Delta V", "change in volume (negative when compressed)"], ["V", "original volume"]], c=["volume-strain"]),
    P("hy-p2", r"Every strain is a **change in a dimension divided by the original dimension**, so none of them has units or a dimensional formula.",
      c=["volume-strain"]),
    T("hy-t1", ["Stress", "Shape changes?", "Volume changes?", "Strain"], [
        ["Longitudinal", "Yes (length)", "Little", r"$\Delta L/L$"],
        ["Shearing", "Yes", "No", r"$\theta$"],
        ["Hydraulic", "No", "Yes", r"$\Delta V/V$"],
    ], title="What each stress changes", quick="Shear changes shape only; hydraulic changes volume only.", c=["three-kinds"]),
    CHK("hy-chk", [
        ("A body under hydraulic stress undergoes a change in:", ["shape only", "volume only", "both shape and volume", "neither"], 1,
         "Pressure acts normally and equally everywhere: the volume shrinks, the shape stays."),
        ("The unit of volume strain is:", [r"m$^3$", "N m$^{-2}$", "it has no unit", "m$^{-3}$"], 2, r"$\Delta V/V$ is a ratio of volumes."),
    ]),
]

NOTE_82 = note("8.2", "9e58c6b1-01c9-4b69-9d34-f2b6ad2c484b", "Stress and strain", [
    sub("stress", "877ae086-6870-4960-bb32-1074bc80ad50", "Restoring Force, Stress, and Its Units", stress),
    sub("longitudinal", "b11461f5-8bf1-42a5-98ca-91ab6172418e", "Longitudinal Stress and Longitudinal Strain", longitudinal),
    sub("shear", "b4400e87-5771-40a9-9d20-a34d13721729", "Shearing Stress and Shearing Strain", shear),
    sub("hydraulic", "2dfd3830-e77f-45ce-ab45-ccf436c0e8dc", "Hydraulic Stress and Volume Strain", hydraulic),
], {
    "restoring-force": con("st-p1", "Restoring force", "Equal and opposite to the applied force in equilibrium."),
    "stress": con("st-fx", "Stress", "F/A; pascal; [ML⁻¹T⁻²]."),
    "three-kinds": con("st-t1", "Three kinds of stress", "Longitudinal, shearing, hydraulic."),
    "longitudinal-stress": con("lo-d1", "Longitudinal stress", "Tensile or compressive; forces normal to the section."),
    "longitudinal-strain": con("lo-fx", "Longitudinal strain", "ΔL/L, no units."),
    "shear-stress": con("sh-p1", "Shearing stress", "Forces parallel to the faces."),
    "shear-strain": con("sh-fx", "Shearing strain", "Δx/L = tan θ ≈ θ."),
    "hydraulic-stress": con("hy-d1", "Hydraulic stress", "Equals the fluid pressure; shape unchanged."),
    "volume-strain": con("hy-fx", "Volume strain", "ΔV/V, no units."),
}, [
    r"Stress = restoring force per unit area $= F/A$; unit Pa; $[ML^{-1}T^{-2}]$.",
    r"Longitudinal strain $\Delta L/L$ (tensile or compressive stress).",
    r"Shearing strain $\Delta x/L = \tan\theta \approx \theta$ (forces parallel to the faces): the shape changes.",
    r"Volume strain $\Delta V/V$ (hydraulic stress = pressure): the volume changes, the shape does not.",
    "Strains have no units or dimensions.",
])

# ============================================================== 8.3 Hooke's law
FIG_8_9 = {"curve": "points", "points": [[0, 0], [0.0038, 285], [0.004, 294], [0.0041, 296], [0.0042, 293], [0.0043, 286]], "straight": 1,
           "x": {"label": "Strain", "max": 0.0045, "ticks": 0.001, "scale": 1},
           "y": {"label": "Stress (10⁶ N m⁻²)", "max": 330, "ticks": 50, "scale": 1e6}, "grid": True, "at": 0.002}
hooke = [
    P("hk-p1", r"Stress and strain take different forms in the three situations of Fig. 8.1. In each, **for small deformations stress and strain are "
               r"proportional**. This is **Hooke's law**.", c=["hooke"]),
    FX("hk-fx", "Hooke's law", r"\text{stress} \propto \text{strain}\quad\Rightarrow\quad \text{stress} = k \times \text{strain}\qquad(8.6)",
       quick=r"Stress $= k\times$ strain for small deformations; $k$ = modulus of elasticity.",
       where=[["k", "modulus of elasticity of the material (N m$^{-2}$ = Pa, since strain has no units)"]], c=["hooke", "modulus"]),
    F("hk", "stress_strain", FIG_8_9,
      r"Stress against strain for a wire (the curve of Exercise 8.2). Play: the load goes up in steps. On the straight part stress $\propto$ strain; its slope is the modulus.",
      c=["hooke"]),
    P("hk-p2", r"Follow {{hk.point|the point}} up {{hk.curve|the curve}}: while it is on the **straight part**, doubling the stress doubles the strain and the "
               r"slope (stress ÷ strain) stays the same, here about $7.5\times10^{10}$ N m$^{-2}$. Beyond the straight part the law no longer holds.",
      c=["hooke", "modulus"]),
    D("hk-d1", "Modulus of elasticity", r"The constant $k$ in stress $= k\times$ strain: **stress divided by strain** in the proportional region. "
                                        r"It is a property of the **material**, with the unit of stress (Pa).",
      quick="Modulus = stress/strain on the straight part; unit Pa.", c=["modulus"]),
    P("hk-p3", r"Hooke's law is an **empirical law**: found by experiment and valid for most materials at small deformations. Some materials "
               r"(rubber, the tissue of the aorta: Section 8.4) **do not** show this linear relationship.", c=["hooke"]),
    DER("hk-der", "A stretched wire behaves like a spring", r"Hooke's law for a wire, $\dfrac{F}{A} = Y\dfrac{\Delta L}{L}$ (Section 8.5)",
        [(r"F = \left(\frac{YA}{L}\right)\Delta L", "multiply both sides by A"),
         (r"F = k_s\,\Delta L,\quad k_s = \frac{YA}{L}", "the form of a spring law, F = kx")],
        r"k_s = \frac{YA}{L}", quick=r"A wire acts as a spring of constant $k_s = YA/L$.", c=["wire-spring"]),
    EX("hk-ex1", r"A steel wire ($Y = 2\times10^{11}$ N m$^{-2}$) is 1.0 m long with a cross-section of 1.0 mm$^2$. What spring constant does it have, "
                 r"and how much does a 100 N load stretch it?",
       [r"$k_s = YA/L = (2\times10^{11})(1\times10^{-6})/1.0 = 2\times10^{5}$ N m$^{-1}$.",
        r"$\Delta L = F/k_s = 100/(2\times10^{5}) = 5\times10^{-4}$ m $= 0.5$ mm (strain $5\times10^{-4}$, well inside the straight part)."],
       c=["wire-spring"]),
    TRAP("hk-tr1", r"The **modulus** ($Y$, a property of the material) is not the **spring constant** of a particular wire ($k_s = YA/L$, which also depends "
                   r"on its size). Cutting a wire in half leaves $Y$ the same but doubles $k_s$.",
         "Y belongs to the material; k = YA/L to the wire.", c=["wire-spring"]),
    CHK("hk-chk", [
        ("Hooke's law holds:", ["for all deformations", "only for small deformations, on the straight part of the stress–strain graph",
                                "only beyond the yield point", "only for liquids"], 1, "It is the proportional (linear) region."),
        ("A wire of spring constant $k$ is cut into two equal halves. Each half has spring constant:", [r"$k/2$", r"$k$", r"$2k$", r"$4k$"], 2,
         r"$k_s = YA/L$; halving $L$ doubles $k_s$."),
    ]),
]

NOTE_83 = note("8.3", "c77dab56-eb41-4701-abc7-9776a91bb070", "Hooke's law", [
    sub("hooke", "2b028d43-1189-495e-9108-a583f7aba271", "Hooke's Law and Modulus of Elasticity", hooke),
], {
    "hooke": con("hk-fx", "Hooke's law", "Stress ∝ strain for small deformations."),
    "modulus": con("hk-d1", "Modulus of elasticity", "Stress/strain; a property of the material; Pa."),
    "wire-spring": con("hk-der", "A wire as a spring", "k = YA/L."),
}, [
    r"Hooke's law: stress $\propto$ strain for small deformations; stress $= k\times$ strain (8.6).",
    r"$k$ = modulus of elasticity: stress ÷ strain, unit Pa, a property of the material.",
    "Hooke's law is empirical: valid for most materials at small deformations.",
    "Rubber and the tissue of the aorta do not obey it.",
    r"A wire acts as a spring of constant $k_s = YA/L$.",
])
