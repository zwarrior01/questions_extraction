from build import *
from t81_83 import FIG_8_9

# ============================================================== 8.5 Elastic moduli
ROD = {"kind": "tension", "F": 1.0e5, "d_mm": 20, "L": 1.0, "material": "steel"}

overview = [
    P("ov-p1", r"The proportional region within the elastic limit (OA in Fig. 8.2) matters most for structural and manufacturing design. There, "
               r"**stress ÷ strain is a constant, the modulus of elasticity**, characteristic of the material. Each kind of stress has its own modulus.",
      c=["moduli"]),
    F("mod", "stress_body", {"kind": "tension", "F": 1e5, "d_mm": 20, "L": 1, "material": "steel", "choose": ["kind", "material"]},
      "One body, three moduli. Tap stretch, shear or all round, then tap a material: the readout shows which modulus applies (Y, G or B) and its value from Tables 8.1–8.3. Play to load and unload.",
      c=["moduli"]),
    T("ov-t1", ["Stress", "Strain", "Modulus", "Applies to"], [
        [r"Tensile or compressive, $\sigma = F/A$", r"$\Delta L/L$", r"Young's modulus $Y = \dfrac{FL}{A\,\Delta L}$", "Solids"],
        [r"Shearing, $\sigma_s = F/A$", r"$\theta$ (pure shear)", r"Shear modulus $G = \dfrac{F}{A\theta}$", "Solids"],
        [r"Hydraulic, $p$", r"$\Delta V/V$", r"Bulk modulus $B = -\dfrac{p}{\Delta V/V}$", "Solids, liquids, gases"],
    ], title="Stress, strain and the elastic moduli (Table 8.4)", quick="Y (length), G (shape), B (volume); only B applies to fluids.",
      c=["moduli"]),
    P("ov-p2", r"Tap {{mod.body|the body}} through the three kinds. Only **bulk modulus** is defined for liquids and gases too: **Young's and shear moduli "
               r"are relevant only for solids**, because only solids have a length and a shape of their own.", c=["moduli"]),
    CHK("ov-chk", [
        ("Which modulus can be defined for a gas?", ["Young's modulus", "shear modulus", "bulk modulus", "none"], 2,
         "Fluids have no shape or length of their own, but they have a volume."),
        ("The SI unit of every elastic modulus is:", ["N m", "N m$^{-2}$", "it has none", "N m$^{-1}$"], 1, "Stress ÷ (unitless) strain: Pa."),
    ]),
]

young = [
    P("yg-p1", r"Experiment shows that for a given material the **magnitude of the strain is the same whether the stress is tensile or compressive**.",
      c=["young"]),
    D("yg-d1", "Young's modulus", r"The ratio of **tensile (or compressive) stress** $\sigma$ to the **longitudinal strain** $\varepsilon$.",
      latex=r"Y = \frac{\sigma}{\varepsilon}\qquad(8.7)", quick="Y = longitudinal stress / longitudinal strain.", c=["young"]),
    DER("yg-der", "Young's modulus in measured quantities", r"$\sigma = F/A$ (8.1), $\varepsilon = \Delta L/L$ (8.2)",
        [(r"Y = \frac{F/A}{\Delta L/L}", "substitute stress and strain"),
         (r"Y = \frac{FL}{A\,\Delta L}", "simplify"),
         (r"\Delta L = \frac{FL}{AY}", "the extension, rearranged")],
        r"Y = \frac{FL}{A\,\Delta L}\qquad(8.8)", quick=r"$Y = FL/(A\Delta L)$; $\Delta L = FL/(AY)$.", c=["young"]),
    FX("yg-fx", "Extension of a rod or wire", r"\Delta L = \frac{FL}{AY}",
       quick=r"$\Delta L = FL/(AY)$: more force or length → more stretch; more area or $Y$ → less.",
       where=[["F", "force along the length (N)"], ["L", "original length (m)"], ["A", r"cross-section, $\pi r^2$ for a round rod (m$^2$)"],
              ["Y", "Young's modulus (Pa)"]], note="The unit of Y is that of stress, N m$^{-2}$ (Pa), because strain has none.", c=["young"]),
    F("ex81", "stress_body", ROD,
      "Example 8.1: a structural steel rod, radius 10 mm, length 1.0 m, stretched by 100 kN. Play to load it; change the force, diameter or length.",
      c=["young"]),
    EX("yg-ex1", r"**Example 8.1** A structural steel rod has a radius of 10 mm and a length of 1.0 m. A 100 kN force stretches it along its length. "
                 r"Find (a) the stress, (b) the elongation and (c) the strain. ($Y = 2.0\times10^{11}$ N m$^{-2}$)",
       [r"Assume one end is clamped and $F$ acts at the other, along the rod. $A = \pi r^2 = 3.14\times(10^{-2})^2 = 3.14\times10^{-4}$ m$^2$.",
        r"(a) Stress $= F/A = (100\times10^3)/(3.14\times10^{-4}) = 3.18\times10^{8}$ N m$^{-2}$.",
        r"(b) $\Delta L = (F/A)L/Y = (3.18\times10^{8})(1)/(2\times10^{11}) = 1.59\times10^{-3}$ m $= 1.59$ mm.",
        r"(c) Strain $= \Delta L/L = 1.59\times10^{-3} = 0.16\%$."], c=["young"]),
    P("yg-p2", r"In the figure, {{ex81.strain-mark|the change in length}} is drawn much larger than 1.59 mm; the readout gives the true value. "
               r"Halve the diameter and the stress, strain and $\Delta L$ all become four times larger.", c=["young"]),
    TRAP("yg-tr1", r"Use the **radius** in $A = \pi r^2$. Example 8.2 gives a **diameter** (3.0 mm), so $r = 1.5$ mm.",
         r"$A = \pi r^2$, with $r = d/2$.", c=["young"]),
    CHK("yg-chk", [
        ("Two wires of the same material: the second has twice the length and twice the radius. Under the same load, its extension compared with the first is:",
         ["the same", "half", "double", "one quarter"], 1, r"$\Delta L \propto L/r^2 = 2/4 = 1/2$."),
        ("The Young's modulus of a wire depends on:", ["its length", "its cross-section", "the material only", "the load"], 2,
         r"$Y$ is a property of the material; $L$, $A$ and $F$ set $\Delta L$, not $Y$."),
    ]),
]

compare = [
    T("cm-t1", ["Substance", "Density ρ (kg m$^{-3}$)", "Young's modulus Y (10$^9$ N m$^{-2}$)", "Ultimate strength σ$_u$ (10$^6$ N m$^{-2}$)", "Yield strength σ$_y$ (10$^6$ N m$^{-2}$)"], [
        ["Aluminium", "2710", "70", "110", "95"], ["Copper", "8890", "110", "400", "200"], ["Iron (wrought)", "7800–7900", "190", "330", "170"],
        ["Steel", "7860", "200", "400", "250"], ["Glass#", "2190", "65", "50", "—"], ["Concrete", "2320", "30", "40", "—"],
        ["Wood#", "525", "13", "50", "—"], ["Bone#", "1900", "9.4", "170", "—"], ["Polystyrene", "1050", "3", "48", "—"],
    ], title="Table 8.1 Young's moduli and yield strengths of some materials", caption="# substance tested under compression",
      quick="Steel 200, copper 110, aluminium 70, glass 65, bone 9.4 (× 10⁹ Pa).", c=["compare-y"]),
    P("cm-p1", r"For **metals Young's moduli are large**: a large force produces only a small change in length. To stretch a thin **steel** wire of "
               r"cross-section 0.1 cm$^2$ by 0.1% needs **2000 N**; aluminium, brass and copper wires of the same area need **690 N, 900 N and 1100 N**.",
      c=["compare-y"]),
    F("cmp", "stress_body", {"kind": "tension", "F": 2000, "A": 1e-5, "L": 1, "material": "steel", "choose": ["material"]},
      r"A wire of cross-section 0.1 cm$^2$ pulled by 2000 N. Tap a material: the same stress gives steel a strain of 0.1%, copper about 0.18%, aluminium nearly 0.3%.",
      c=["compare-y"]),
    P("cm-p2", r"Tap through the materials under {{cmp.body|the same wire}}: the larger $Y$, the smaller {{cmp.strain-mark|the stretch}}. "
               r"So **steel is more elastic than copper, brass and aluminium**, and is preferred in heavy-duty machines and structures. "
               r"**Wood, bone, concrete and glass** have rather small Young's moduli.", c=["compare-y"]),
    TRAP("cm-tr1", r"At a fixed stress the strain is $\sigma/Y$: **larger $Y$, smaller strain**. A steep stress–strain line means a large $Y$, which is "
                   r"**stiffness**, not the same as **strength** (glass has $Y$ close to aluminium's but a far smaller ultimate strength).",
         "Large Y = stiff; strength is a different column of Table 8.1.", c=["compare-y"]),
    CHK("cm-chk", [
        ("Under the same stress, which wire stretches least?", ["aluminium", "copper", "steel", "bone"], 2, "Steel has the largest Y in Table 8.1."),
        (r"Equal stresses act on steel ($Y = 200$ GPa) and aluminium ($Y = 70$ GPa) wires. The ratio of their strains, steel : aluminium, is about:",
         ["1 : 1", "7 : 20", "20 : 7", "1 : 3"], 1, r"Strain $= \sigma/Y$, so the ratio is $70 : 200 = 7 : 20$."),
    ]),
]

wires = [
    P("wr-p1", r"Real loads stretch or squeeze **several pieces** at once. For each piece use $\Delta L = TL/(AY)$, where $T$ is the force that piece "
               r"actually carries. Pieces **in a line** (end to end) carry the **same tension** if nothing hangs between them, and their extensions add.",
      c=["series-wires"]),
    F("pair", "hanging_wires", {"wires": [{"L": 2.2, "d_mm": 3.0, "material": "copper", "name": "Copper"}, {"L": 1.6, "d_mm": 3.0, "material": "steel", "name": "Steel"}], "F": 180},
      "Example 8.2: copper (2.2 m) and steel (1.6 m) wires, both 3.0 mm in diameter, joined end to end and loaded. Play to apply the load; both carry the same tension.",
      c=["series-wires"]),
    EX("wr-ex1", r"**Example 8.2** A copper wire of length 2.2 m and a steel wire of length 1.6 m, both of diameter 3.0 mm, are connected end to end. "
                 r"Stretched by a load, the net elongation is 0.70 mm. Find the load. ($Y_c = 1.1\times10^{11}$, $Y_s = 2.0\times10^{11}$ N m$^{-2}$)",
       [r"Same tension $W$ and same area $A$ in both, so $W/A = Y_c\,\Delta L_c/L_c = Y_s\,\Delta L_s/L_s$.",
        r"$\dfrac{\Delta L_c}{\Delta L_s} = \dfrac{Y_s}{Y_c}\cdot\dfrac{L_c}{L_s} = \dfrac{2.0}{1.1}\times\dfrac{2.2}{1.6} = 2.5$.",
        r"$\Delta L_c + \Delta L_s = 7.0\times10^{-4}$ m gives $\Delta L_c = 5.0\times10^{-4}$ m, $\Delta L_s = 2.0\times10^{-4}$ m.",
        r"$W = \dfrac{AY_c\Delta L_c}{L_c} = \pi(1.5\times10^{-3})^2\times\dfrac{(5.0\times10^{-4})(1.1\times10^{11})}{2.2} \approx 1.8\times10^{2}$ N."],
       c=["series-wires"]),
    P("wr-p2", r"In the figure {{pair.wire-1|the copper wire}} stretches more than {{pair.wire-2|the steel wire}}: it is longer **and** has the smaller $Y$. "
               r"Both carry {{pair.tension-1|the same tension}}, equal to {{pair.load|the load}}.", c=["series-wires"]),
    F("pyr", "human_pyramid", {"M": 280, "m": 60, "L_cm": 50, "r_cm": 2.0},
      "Example 8.3 (Fig. 8.4): the whole pyramid rests on the legs of the performer lying on his back. Play: the performers climb on and his thighbones are squeezed.",
      c=["compression-example"]),
    EX("wr-ex2", r"**Example 8.3** In a human pyramid the total mass of the performers, tables and plaques is 280 kg; the performer at the bottom, lying on "
                 r"his back, has a mass of 60 kg. Each of his thighbones (femurs) is 50 cm long with an effective radius of 2.0 cm. By how much is each "
                 r"compressed? ($Y_{\text{bone}} = 9.4\times10^9$ N m$^{-2}$)",
       [r"Mass supported by his legs $= 280 - 60 = 220$ kg; weight $= 220\times9.8 = 2156$ N.",
        r"Each femur carries $\tfrac12(2156) = 1078$ N; $A = \pi(2\times10^{-2})^2 = 1.26\times10^{-3}$ m$^2$.",
        r"$\Delta L = \dfrac{FL}{YA} = \dfrac{1078\times0.5}{9.4\times10^9\times1.26\times10^{-3}} = 4.55\times10^{-5}$ m.",
        r"Fractional decrease $\Delta L/L = 0.000091$, i.e. $0.0091\%$: a very small change."], c=["compression-example"]),
    P("wr-p3", r"Watch {{pyr.load|the load on his legs}} grow as {{pyr.pyramid|the pyramid}} is built; {{pyr.femur|each femur}} carries half of it. "
               r"{{pyr.bone|The magnified femur}} shows the compression, which in reality is less than a twentieth of a millimetre.",
      c=["compression-example"]),
    F("f811", "hanging_wires", {"wires": [{"L": 1.5, "d_mm": 2.5, "material": "steel", "name": "Steel", "m": 4.0}, {"L": 1.0, "d_mm": 2.5, "material": "brass", "name": "Brass", "m": 6.0}]},
      "Fig. 8.11 (Exercise 8.5): a 4.0 kg mass hangs below the steel wire and a 6.0 kg mass below the brass wire. Play: the masses are hung on one at a time.",
      c=["series-wires"]),
    TRAP("wr-tr1", r"When a mass hangs **between** two wires, the tensions differ: in Fig. 8.11 {{f811.wire-1|the steel wire}} carries **both** masses "
                   r"(10 kg, 98 N) while {{f811.wire-2|the brass wire}} carries only 6 kg (58.8 N). Play the figure: when only the lower mass is on, "
                   r"{{f811.tension-1|$T_1$}} and {{f811.tension-2|$T_2$}} are equal; hanging the 4 kg mass raises only $T_1$.",
         "Each wire carries everything hanging below it.", c=["series-wires"]),
    CHK("wr-chk", [
        ("In Fig. 8.11, the tension in the upper steel wire is the weight of:", ["4.0 kg", "6.0 kg", "10.0 kg", "2.0 kg"], 2,
         "It holds both masses."),
        ("Two wires of the same material and area, lengths L and 2L, are joined end to end and loaded. Their extensions are in the ratio:",
         ["1 : 1", "1 : 2", "2 : 1", "1 : 4"], 1, r"Same $T$, $A$, $Y$: $\Delta L \propto L$."),
    ]),
]

shear_mod = [
    D("sm-d1", "Shear modulus (modulus of rigidity)", r"The ratio of **shearing stress** to the corresponding **shearing strain**, written $G$.",
      quick="G = shearing stress / shearing strain.", c=["shear-modulus"]),
    DER("sm-der", "Shear modulus in measured quantities", r"shearing stress $\sigma_s = F/A$, shearing strain $= \Delta x/L = \theta$",
        [(r"G = \frac{F/A}{\Delta x/L} = \frac{FL}{A\,\Delta x}", "(8.10)"),
         (r"G = \frac{F/A}{\theta} = \frac{F}{A\theta}", r"(8.11), using strain $= \theta$"),
         (r"\sigma_s = G\theta", "(8.12), Hooke's law for shear")],
        r"\Delta x = \frac{FL}{AG}", quick=r"$G = FL/(A\Delta x) = F/(A\theta)$; $\sigma_s = G\theta$.", c=["shear-modulus"]),
    T("sm-t1", ["Material", "G (10$^9$ N m$^{-2}$ or GPa)"], [
        ["Aluminium", "25"], ["Brass", "36"], ["Copper", "42"], ["Glass", "23"], ["Iron", "70"], ["Lead", "5.6"], ["Nickel", "77"],
        ["Steel", "84"], ["Tungsten", "150"], ["Wood", "10"]], title="Table 8.2 Shear moduli of some common materials",
      quick="G is generally less than Y; for most materials G ≈ Y/3.", c=["shear-modulus"]),
    P("sm-p1", r"The unit of $G$ is N m$^{-2}$ (Pa). Comparing Tables 8.1 and 8.2, the shear modulus is **generally less than Young's modulus**; for most "
               r"materials $G \approx Y/3$ (steel: 84 against 200 GPa).", c=["shear-modulus"]),
    F("slab", "shear_slab", {"F": 9.0e4, "side": 0.5, "thickness": 0.1, "material": "lead", "choose": ["material"]},
      "Example 8.4 (Fig. 8.5): a lead slab 50 cm square and 10 cm thick, riveted to the floor, with a shearing force on its narrow top face. Play to push and release; tap another material.",
      c=["shear-example"]),
    EX("sm-ex1", r"**Example 8.4** A square lead slab of side 50 cm and thickness 10 cm is subject to a shearing force (on its narrow face) of "
                 r"$9.0\times10^4$ N. The lower edge is riveted to the floor. How much will the upper edge be displaced? ($G_{\text{lead}} = 5.6\times10^9$ N m$^{-2}$)",
       [r"The force is parallel to the narrow face, of area $A = 50\ \text{cm}\times10\ \text{cm} = 0.5\times0.1 = 0.05$ m$^2$.",
        r"Stress $= F/A = 9.0\times10^4/0.05 = 1.80\times10^6$ N m$^{-2}$.",
        r"Strain $= \Delta x/L = $ stress$/G$, so $\Delta x = (\text{stress}\times L)/G = (1.8\times10^6\times0.5)/(5.6\times10^9)$.",
        r"$\Delta x = 1.6\times10^{-4}$ m $= 0.16$ mm.",
        r"(The book's working prints $9.4\times10^4$ N in one line; its own stress $1.80\times10^6$ N m$^{-2}$ and answer 0.16 mm follow from $9.0\times10^4$ N.)"],
       c=["shear-example"]),
    P("sm-p2", r"{{slab.force|The force}} acts along the top; {{slab.slab|the slab}} leans so that {{slab.displacement|the top edge moves by $\Delta x$}} and "
               r"the sides turn through {{slab.angle|$\theta = \Delta x/L$}}. $L$ is the height (50 cm); $A$ is the face the force acts **along**, "
               r"not the face it acts on.", c=["shear-example"]),
    TRAP("sm-tr1", r"In shear, $A$ is the area **parallel** to the force (the face it slides), and $L$ is the distance **perpendicular** to it. Mixing "
                   r"these up is the commonest error in Example 8.4-type problems.", "Shear: A parallel to F, L perpendicular to it.",
         c=["shear-example"]),
    CHK("sm-chk", [
        ("Another name for the shear modulus is:", ["Young's modulus", "modulus of rigidity", "bulk modulus", "compressibility"], 1,
         "Rigidity: resistance to change of shape."),
        ("For most materials the shear modulus G is about:", ["3Y", "Y", "Y/3", "Y/10"], 2, "G ≈ Y/3, e.g. steel 84 GPa vs 200 GPa."),
    ]),
]

bulk = [
    P("bk-p1", r"A body submerged in a fluid undergoes a **hydraulic stress** (equal in magnitude to the hydraulic pressure) and its volume decreases, "
               r"giving a **volume strain** $\Delta V/V$ (8.5).", c=["bulk"]),
    D("bk-d1", "Bulk modulus", r"The ratio of **hydraulic stress** to the corresponding **hydraulic (volume) strain**.",
      latex=r"B = -\frac{p}{\Delta V/V}\qquad(8.12)", quick=r"$B = -p/(\Delta V/V)$; always positive.", c=["bulk"]),
    FX("bk-fx", "Bulk modulus", r"B = -\frac{p}{\Delta V/V}",
       quick=r"$B = -p/(\Delta V/V)$; the minus sign makes $B$ positive.",
       where=[["p", "increase in pressure (the hydraulic stress)"], [r"\Delta V/V", "fractional change in volume (negative under compression)"]],
       note=r"An increase in pressure decreases the volume: $p$ positive, $\Delta V$ negative, so $B > 0$ for a system in equilibrium. Unit: Pa.", c=["bulk"]),
    F("bkf", "stress_body", {"kind": "hydraulic", "p": 100, "material": "water", "choose": ["material"]},
      "A body under 100 MPa of fluid pressure. Tap a material: water shrinks by about 4.5%, glass by about 0.3%, steel by less than 0.1%.",
      c=["bulk"]),
    P("bk-p2", r"Tap through the materials: {{bkf.force|the same pressure}} squeezes {{bkf.body|water}} far more than glass or steel. The readout gives "
               r"$\Delta V/V = -p/B$ each time.", c=["bulk"]),
    TRAP("bk-tr1", r"The minus sign belongs to the **definition**, not to $B$. $B$ itself is always **positive**; it is $\Delta V$ that is negative when $p$ rises.",
         r"$B$ is positive; $\Delta V$ is negative.", c=["bulk"]),
    CHK("bk-chk", [
        ("The negative sign in $B = -p/(\\Delta V/V)$ shows that:", ["B is negative", "an increase in pressure decreases the volume",
                                                                     "the pressure is negative", "volume strain has a unit"], 1,
         r"$p > 0$ gives $\Delta V < 0$; the sign keeps $B$ positive."),
        ("A liquid of bulk modulus $2\\times10^9$ Pa is put under an extra pressure of $2\\times10^7$ Pa. Its fractional change in volume is:",
         [r"$-1\%$", r"$-0.1\%$", r"$-10\%$", r"$+1\%$"], 0, r"$\Delta V/V = -p/B = -0.01$."),
    ]),
]

compress = [
    FX("cp-fx", "Compressibility", r"k = \frac{1}{B} = -\frac{1}{\Delta p}\times\frac{\Delta V}{V}\qquad(8.13)",
       quick=r"Compressibility $k = 1/B$: fractional change in volume per unit increase in pressure.",
       where=[["k", "compressibility (Pa$^{-1}$)"], [r"\Delta p", "increase in pressure"]], c=["compressibility"]),
    T("cp-t1", ["", "Material", "B (10$^9$ N m$^{-2}$ or GPa)"], [
        ["Solids", "Aluminium", "72"], ["", "Brass", "61"], ["", "Copper", "140"], ["", "Glass", "37"], ["", "Iron", "100"], ["", "Nickel", "260"],
        ["", "Steel", "160"], ["Liquids", "Water", "2.2"], ["", "Ethanol", "0.9"], ["", "Carbon disulphide", "1.56"], ["", "Glycerine", "4.76"],
        ["", "Mercury", "25"], ["Gases", "Air (at STP)", r"$1.0\times10^{-4}$"]], title="Table 8.3 Bulk moduli of some common materials",
      quick="Solids ≫ liquids ≫ gases in B.", c=["compressibility"]),
    P("cp-p1", r"The bulk moduli of **solids are much larger than those of liquids**, which are again **much larger than that of gases** (air). So solids "
               r"are the **least compressible** and gases the **most**: gases are about a **million times** more compressible than solids, and their "
               r"compressibility varies with pressure and temperature.", c=["compressibility"]),
    P("cp-p2", r"The reason is how tightly neighbours hold each other: **tight coupling between neighbouring atoms** in solids, weaker binding in liquids, and "
               r"**very poor coupling** between gas molecules.", c=["compressibility"]),
    F("ocean", "stress_body", {"kind": "hydraulic", "p": 30, "material": "water"},
      r"Example 8.5: water at the bottom of the Indian Ocean, under 3000 m of water ($3\times10^7$ N m$^{-2}$). Play to apply the pressure.",
      c=["ocean-example"]),
    EX("cp-ex1", r"**Example 8.5** The average depth of the Indian Ocean is about 3000 m. Find the fractional compression $\Delta V/V$ of water at the bottom. "
                 r"($B_{\text{water}} = 2.2\times10^9$ N m$^{-2}$, $g = 10$ m s$^{-2}$)",
       [r"Pressure of the 3000 m column: $p = h\rho g = 3000\times1000\times10 = 3\times10^{7}$ N m$^{-2}$.",
        r"$\Delta V/V = $ stress$/B = (3\times10^7)/(2.2\times10^9) = 1.36\times10^{-2}$, i.e. a **1.36%** compression."], c=["ocean-example"]),
    P("cp-p3", r"In the figure, {{ocean.force|the pressure of the water above}} acts normally all round and {{ocean.body|the water at the bottom}} loses about "
               r"1.4% of its volume: small, which is why liquids are usually treated as incompressible.", c=["ocean-example"]),
    TRAP("cp-tr1", r"Example 8.5 quotes the **magnitude**, 1.36%. With signs, $\Delta V/V = -1.36\times10^{-2}$ (the volume decreases).",
         r"Magnitude 1.36%; with sign, $-1.36\times10^{-2}$.", c=["ocean-example"]),
    CHK("cp-chk", [
        ("Which is the most compressible?", ["steel", "water", "mercury", "air"], 3, "Air has the smallest B, so the largest k = 1/B."),
        ("Solids are least compressible because:", ["their atoms are tightly coupled to their neighbours", "they are heavy",
                                                    "they have no volume strain", "they have a definite colour"], 0,
         "Tight interatomic coupling resists squeezing."),
    ]),
]

poisson = [
    P("po-p1", r"A deforming force in one direction can produce strains in other directions too. Stretch a wire and it gets **longer and thinner**. "
               r"The strain perpendicular to the applied force is the **lateral strain**.", c=["poisson"]),
    F("poi", "stress_body", {"kind": "tension", "F": 1e5, "d_mm": 20, "L": 1, "material": "steel", "poisson": 0.29},
      "A steel rod stretched along its length gets thinner. Play to load it; move Poisson's ratio and the readout gives the lateral strain.",
      c=["poisson"]),
    P("po-p2", r"As {{poi.body|the rod}} lengthens by {{poi.strain-mark|$\Delta L$}}, its diameter shrinks by $\Delta d$. Simon Poisson found that, **within the "
               r"elastic limit, lateral strain is directly proportional to longitudinal strain**.", c=["poisson"]),
    FX("po-fx", "Poisson's ratio", r"\text{Poisson's ratio} = \frac{\Delta d/d}{\Delta L/L} = \frac{\Delta d}{\Delta L}\times\frac{L}{d}",
       quick=r"Poisson's ratio $= (\Delta d/d)/(\Delta L/L)$: a pure number.",
       where=[[r"\Delta d/d", "lateral strain (contraction of the diameter)"], [r"\Delta L/L", "longitudinal strain"]],
       note="A ratio of two strains: no units or dimensions; depends only on the material. Steels 0.28–0.30; aluminium alloys about 0.33.",
       c=["poisson"]),
    EX("po-ex1", r"The steel rod of Example 8.1 (diameter 20 mm) has a longitudinal strain of $1.59\times10^{-3}$. With Poisson's ratio 0.29, by how much does its diameter shrink?",
       [r"Lateral strain $= 0.29\times1.59\times10^{-3} = 4.6\times10^{-4}$.",
        r"$\Delta d = 4.6\times10^{-4}\times20$ mm $\approx 9\times10^{-3}$ mm, about 9 micrometres."], c=["poisson"]),
    TRAP("po-tr1", r"Poisson's ratio is defined with the magnitudes of the two strains (NCERT). The diameter **decreases** while the length increases; one "
                   r"elastic constant ($Y$) cannot describe both, which is why Poisson's ratio is needed.", "Two strains, two constants: Y and Poisson's ratio.",
         c=["poisson"]),
    CHK("po-chk", [
        ("Poisson's ratio has the unit:", ["N m$^{-2}$", "m", "none", "N"], 2, "It is a ratio of two strains."),
        ("A wire with Poisson's ratio 0.3 has a longitudinal strain of 0.002. Its lateral strain is:", ["0.0006", "0.006", "0.0067", "0.3"], 0,
         r"$0.3\times0.002 = 0.0006$."),
    ]),
]

energy = [
    P("pe-p1", r"When a wire is put under tensile stress, **work is done against the interatomic forces**. This work is stored in the wire as **elastic "
               r"potential energy**.", c=["elastic-energy"]),
    DER("pe-der", "Energy stored in a stretched wire", r"a wire of length $L$, area $A$, stretched by $l$; from (8.8) $F = YA\,(l/L)$",
        [(r"dW = F\,dl = \frac{YA\,l}{L}\,dl", "work for a further small stretch dl"),
         (r"W = \int_0^{l}\frac{YA\,l'}{L}\,dl' = \frac{YA}{2L}\,l^2", "add up from 0 to l"),
         (r"W = \tfrac12\,Y\left(\frac{l}{L}\right)^2 AL", "rearrange; AL is the volume"),
         (r"W = \tfrac12\times\text{stress}\times\text{strain}\times\text{volume}", "since Y(l/L) = stress and l/L = strain")],
        r"u = \frac{U}{AL} = \tfrac12\,\sigma\varepsilon\qquad(8.14)", quick=r"$U = \tfrac12 Fl$; per unit volume $u = \tfrac12\sigma\varepsilon$.",
        c=["elastic-energy"]),
    F("en", "stress_strain", dict(FIG_8_9, energy=True),
      r"The energy stored per unit volume is the area under the straight part of the stress–strain graph, $\tfrac12\times$ stress $\times$ strain. Play or move the strain.",
      c=["energy-area"]),
    P("pe-p2", r"On the graph, {{en.energy|the shaded triangle}} under {{en.curve|the straight line}} up to {{en.point|the point}} has area "
               r"$\tfrac12\sigma\varepsilon$: the energy per unit volume. At strain 0.002 and stress $150\times10^6$ N m$^{-2}$ that is "
               r"$1.5\times10^{5}$ J m$^{-3}$.", c=["energy-area"]),
    FX("pe-fx", "Elastic energy", r"U = \tfrac12 F\,l,\qquad u = \tfrac12\sigma\varepsilon = \tfrac12 Y\varepsilon^2 = \frac{\sigma^2}{2Y}",
       quick=r"$U = \tfrac12Fl$; $u = \tfrac12\sigma\varepsilon = \sigma^2/(2Y)$.",
       where=[["U", "energy stored in the whole wire"], ["u", "energy per unit volume (J m$^{-3}$)"], ["l", "extension"]], c=["elastic-energy"]),
    EX("pe-ex1", r"The steel rod of Example 8.1 ($F = 100$ kN, extension 1.59 mm) is stretched slowly. How much energy does it store?",
       [r"$U = \tfrac12 F l = \tfrac12\times10^5\times1.59\times10^{-3} \approx 80$ J.",
        r"Check per volume: $u = \tfrac12\sigma\varepsilon = \tfrac12(3.18\times10^8)(1.59\times10^{-3}) = 2.5\times10^5$ J m$^{-3}$; volume $= 3.14\times10^{-4}$ m$^3$, so $U \approx 80$ J."],
       c=["elastic-energy"]),
    TRAP("pe-tr1", r"The stored energy is $\tfrac12Fl$, **not** $Fl$: the force grows from 0 to $F$ as the wire stretches, so the average force is $F/2$.",
         r"$U = \tfrac12 Fl$, not $Fl$.", c=["elastic-energy"]),
    CHK("pe-chk", [
        ("The elastic potential energy per unit volume of a stretched wire is:", [r"$\sigma\varepsilon$", r"$\tfrac12\sigma\varepsilon$", r"$2\sigma\varepsilon$",
                                                                                  r"$\sigma/\varepsilon$"], 1, "Area of the triangle under the straight line."),
        ("A wire's extension is doubled (still elastic). The stored energy becomes:", ["double", "four times", "half", "unchanged"], 1,
         r"$U = \frac{YA}{2L}l^2 \propto l^2$."),
    ]),
]

NOTE_85 = note("8.5", "0c8b873a-3104-4b88-a0f0-182c7e8d5822", "Elastic moduli", [
    sub("overview", "c46be674-7cb7-4b71-8b3c-3fbc3e62a0bd", "Overview of Elastic Moduli", overview),
    sub("young", "705598d5-2bd0-4b15-b34f-8727eff6d4bf", "Young's Modulus and Longitudinal Extension", young),
    sub("compare-y", "b2530214-36c4-4ab4-aa2e-1789fbb9a222", "Comparing Young's Modulus of Materials", compare),
    sub("wires", "0b986111-dbad-49a1-832b-0f284d39a756", "Longitudinal Deformation of Rods and Connected Wires", wires),
    sub("shear-modulus", "d1685c57-15bc-4527-a2e7-e969e27d30ad", "Shear Modulus and Modulus of Rigidity", shear_mod),
    sub("bulk", "461f55eb-3808-43df-b9da-083cdd189702", "Bulk Modulus and Hydraulic Compression", bulk),
    sub("compressibility", "0a905527-74f6-446f-a3cb-c57553b99802", "Compressibility and Material Comparisons", compress),
    sub("poisson", "c970cf0e-b754-4620-ba32-f23e02a26fdd", "Poisson's Ratio and Lateral Strain", poisson),
    sub("elastic-energy", "8b714336-517a-4577-bdae-6b8591f70f44", "Elastic Potential Energy of a Stretched Wire", energy),
], {
    "moduli": con("ov-t1", "Three moduli", "Y (length), G (shape), B (volume)."),
    "young": con("yg-der", "Young's modulus", "Y = FL/(AΔL); ΔL = FL/(AY)."),
    "compare-y": con("cm-p1", "Comparing materials", "Steel needs 2000 N where aluminium needs 690 N."),
    "series-wires": con("wr-p1", "Wires in a line", "Same tension if nothing hangs between; extensions add."),
    "compression-example": con("wr-ex2", "Human pyramid", "Each femur compressed by 4.55 × 10⁻⁵ m."),
    "shear-modulus": con("sm-der", "Shear modulus", "G = FL/(AΔx) = F/(Aθ); G ≈ Y/3."),
    "shear-example": con("sm-ex1", "Lead slab", "Δx = 0.16 mm."),
    "bulk": con("bk-fx", "Bulk modulus", "B = −p/(ΔV/V), positive."),
    "compressibility": con("cp-fx", "Compressibility", "k = 1/B; gases ≫ liquids ≫ solids."),
    "ocean-example": con("cp-ex1", "Ocean floor", "ΔV/V = 1.36%."),
    "poisson": con("po-fx", "Poisson's ratio", "(Δd/d)/(ΔL/L); steel 0.28–0.30."),
    "elastic-energy": con("pe-der", "Elastic energy", "U = ½Fl; u = ½σε."),
    "energy-area": con("pe-p2", "Energy as area", "Triangle under the straight line."),
}, [
    r"$Y = \dfrac{F/A}{\Delta L/L} = \dfrac{FL}{A\Delta L}$; the same for tension and compression.",
    r"$G = \dfrac{F}{A\theta} = \dfrac{FL}{A\Delta x}$; $G \approx Y/3$; $Y$ and $G$ apply only to solids.",
    r"$B = -\dfrac{p}{\Delta V/V} > 0$; compressibility $k = 1/B$; $B$: solids $\gg$ liquids $\gg$ gases.",
    r"Poisson's ratio $= \dfrac{\Delta d/d}{\Delta L/L}$, no units (steel 0.28–0.30).",
    r"Elastic energy $U = \tfrac12 Fl$; per unit volume $u = \tfrac12\sigma\varepsilon$.",
])
