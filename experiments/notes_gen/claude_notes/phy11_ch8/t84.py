from build import *

# ============================================================== 8.4 Stress-strain curve
TEST = {"curve": "metal", "at": 0.45, "unload": True, "specimen": True, "regions": True}

testing = [
    P("tt-p1", r"The relation between stress and strain for a material under tension is found **by experiment**. In a **tensile test** a test cylinder "
               r"or wire is stretched by a force that is **increased in steps**; at each step the force and the change in length are recorded. "
               r"Stress (force ÷ area) is then plotted against strain (fractional change in length).", c=["tensile-test"]),
    F("tt", "stress_strain", TEST,
      "Fig. 8.2: a typical stress–strain curve for a metal, with the test wire beside it. Play: the force rises, the point climbs to C and the wire stretches; "
      "then the load is removed. Move the strain slider, or tap A, B, C, D or E. (Not to scale: A is below 1% strain, E near 30%.)",
      c=["tensile-test", "proportional-region"]),
    P("tt-p2", r"As the test runs, {{tt.point|the point}} climbs {{tt.curve|the curve}} while {{tt.specimen|the test wire}} lengthens. "
               r"From O to {{tt.proportional-limit|A}} the curve is a **straight line**: Hooke's law is obeyed, and when the force is removed "
               r"the wire returns to its original length. In this region the solid behaves as an **elastic body**.",
      c=["proportional-region"]),
    D("tt-d1", "Proportional limit", r"The point **A**, where the straight (Hooke's law) part of the curve ends. Up to A, stress $\propto$ strain.",
      quick="A: end of the straight part (Hooke's law).", c=["proportional-region"]),
    P("tt-p3", r"Analogous curves can be drawn for compression and for shear. The curves **vary from material to material**: they show how a given "
               r"material deforms as the load increases, which is what a designer needs.", c=["tensile-test"]),
    TRAP("tt-tr1", r"The strain axis is not to scale: in a metal the straight part ends **below 1% strain**, while fracture comes near **30%**. "
                   r"The “elastic” part is a tiny sliver of the whole curve.", "Elastic region: under 1% strain; fracture near 30%.",
         c=["proportional-region"]),
    CHK("tt-chk", [
        ("In the region OA of the stress–strain curve of a metal:", ["stress is proportional to strain", "the wire has broken",
                                                                     "strain increases with no increase in stress", "a permanent set appears"], 0,
         "OA is the straight, Hooke's-law part."),
        ("In a tensile test the force is:", ["applied all at once", "increased gradually in steps while the extension is recorded",
                                             "kept constant", "applied sideways"], 1, r"The force is raised step by step and $\Delta L$ noted each time."),
    ]),
]

yielding = [
    P("yd-p1", r"From {{tt.proportional-limit|A}} to {{tt.yield-point|B}} stress and strain are **no longer proportional**, yet the body **still returns to "
               r"its original dimensions** when the load is removed. Tap A and B on the curve and compare.", c=["yield"]),
    D("yd-d1", "Yield point and yield strength", r"**B**, the **yield point** (also called the **elastic limit**); the stress there is the "
                                                 r"**yield strength** $\sigma_y$ of the material.",
      quick="B = yield point (elastic limit); its stress is the yield strength σ_y.", c=["yield"]),
    P("yd-p2", r"Load the wire beyond B and the stress exceeds the yield strength: **strain increases rapidly even for a small change in stress** "
               r"(the portion from B to D). Now remove the load at a point C between B and D. Play the figure: the point comes down "
               r"{{tt.unloading|along the unloading line}}, parallel to OA, and reaches zero stress at {{tt.permanent-set|a strain that is not zero}}. "
               r"The wire beside it ends up longer than it started.", c=["permanent-set"]),
    D("yd-d2", "Permanent set (plastic deformation)", r"When a body loaded beyond the yield point is unloaded, it **does not regain its original dimension**: "
                                                       r"even at zero stress the strain is not zero. The material has a **permanent set**; the deformation is "
                                                       r"**plastic deformation**.", quick="Beyond B, unloading leaves a permanent set: plastic deformation.",
      c=["permanent-set"]),
    F("reg", "stress_strain", {"curve": "metal", "at": 0.12, "unload": True, "regions": True},
      "The same curve with its two regions. Drag the strain from inside the green elastic region to the red plastic region and watch what unloading does.",
      c=["yield", "permanent-set"]),
    P("yd-p3", r"Everything up to B lies in {{reg.elastic-region|the elastic region}}: unloading returns the wire to O. Past B you are in "
               r"{{reg.plastic-region|the plastic region}}, and every unloading leaves a set.", c=["yield", "permanent-set"]),
    T("yd-t1", ["Point", "Name", "What happens"], [
        ["A", "Proportional limit", "End of the straight line; Hooke's law holds up to here"],
        ["B", "Yield point (elastic limit), stress $\\sigma_y$", "Up to here the wire still returns to O when unloaded"],
        ["C", "Any point between B and D", "Unloaded from here: a permanent set remains"],
        ["D", "Ultimate tensile strength $\\sigma_u$", "The greatest stress on the curve"],
        ["E", "Fracture point", "The wire breaks"],
    ], title="The points of Fig. 8.2", quick="A proportional limit, B yield point, D ultimate strength, E fracture.", c=["yield"]),
    TRAP("yd-tr1", r"The **proportional limit** (A) and the **elastic limit** (B) are different points. Between them the material is **elastic but does not obey "
                   r"Hooke's law**.", "A and B differ: between them elastic but not linear.", c=["yield"]),
    CHK("yd-chk", [
        ("A wire is loaded to a point between A and B and then unloaded. It:", ["returns to its original length", "keeps a permanent set",
                                                                                 "breaks", "becomes shorter than before"], 0,
         "Up to the yield point B the deformation is elastic, even though it is not linear past A."),
        ("The stress at the yield point is called:", ["ultimate tensile strength", "yield strength", "breaking stress", "modulus of elasticity"], 1,
         r"B is the yield point; its stress is the yield strength $\sigma_y$."),
    ]),
]

fracture = [
    F("brk", "stress_strain", {"curve": "metal", "specimen": True},
      "Play the test to the end: the wire stretches, thins (necks) after D and breaks at E.", c=["uts", "ductile-brittle"]),
    P("fr-p1", r"{{brk.ultimate|The point D}} is the **ultimate tensile strength** $\sigma_u$: the greatest stress on the curve. Beyond D, additional strain "
               r"is produced **even by a reduced applied force**: watch {{brk.specimen|the wire}} neck, and fracture occurs at {{brk.fracture|E}}.",
      c=["uts"]),
    D("fr-d1", "Ultimate tensile strength", r"The stress at **D**, the maximum of the stress–strain curve, written $\sigma_u$.",
      quick="σ_u: the maximum stress, at D.", c=["uts"]),
    D("fr-d2", "Brittle and ductile", r"If the ultimate strength and fracture points **D and E are close**, the material is **brittle**; if they are "
                                      r"**far apart**, it is **ductile**.", quick="D and E close: brittle. Far apart: ductile.", c=["ductile-brittle"]),
    T("fr-t1", ["", "Ductile", "Brittle"], [
        ["D and E on the curve", "Far apart", "Close together"],
        ["Plastic stretching before breaking", "Large", "Very little"],
        ["Examples", "Copper, aluminium, mild steel, brass", "Glass, cast iron, concrete"],
        ["Use", "Drawn into wires, bent into shape", "Breaks without warning"],
    ], title="Ductile and brittle materials", quick="Ductile: long plastic stretch (copper). Brittle: almost none (glass).", c=["ductile-brittle"]),
    P("fr-p2", r"This answers one question of Section 8.1: **glass is brittle** (its D and E almost coincide, and from Table 8.1 its ultimate strength is only "
               r"about $50\times10^6$ N m$^{-2}$), while **brass is ductile**.", c=["ductile-brittle"]),
    TRAP("fr-tr1", r"After D the **force falls** while the wire keeps stretching. This is not the wire recovering: it is thinning (necking) on its way to "
                   r"fracture.", "Past D the force falls but the wire is failing, not recovering.", c=["uts"]),
    CHK("fr-chk", [
        ("The maximum stress a wire can withstand on its stress–strain curve is the:", ["yield strength", "ultimate tensile strength", "elastic limit",
                                                                                        "proportional limit"], 1, r"Point D, $\sigma_u$."),
        ("For a brittle material the points D and E are:", ["far apart", "close together", "the same as A and B", "below the yield point"], 1,
         "Little plastic deformation between the maximum stress and fracture."),
    ]),
]

elastomers = [
    F("ao", "stress_strain", {"curve": "tissue", "at": 0.8, "unload": True, "specimen": True},
      "Fig. 8.3: stress–strain curve for the elastic tissue of the aorta, the large vessel carrying blood from the heart. Play: it stretches a lot, "
      "stiffens as it stretches, and comes back when the load is removed.", c=["elastomer"]),
    P("el-p1", r"Stress–strain behaviour varies from material to material. **Rubber** can be pulled to several times its length and still return to its "
               r"shape. For the aorta tissue, {{ao.curve|the curve}} shows a **very large elastic region**, yet the material **does not obey Hooke's law** "
               r"over most of it, and there is **no well-defined plastic region**. {{ao.specimen|The specimen}} comes back after being stretched by 80%.",
      c=["elastomer"]),
    D("el-d1", "Elastomers", r"Substances like **the tissue of the aorta and rubber**, which can be stretched to cause **large strains** (and still return).",
      quick="Elastomers: large elastic strains, not Hookean (rubber, aorta tissue).", c=["elastomer"]),
    P("el-p2", r"The slope of {{ao.point|the curve at the point}} grows as the strain grows: the tissue is **easy to stretch at first and stiffens** as it "
               r"stretches: it gives easily with each heartbeat but resists being over-stretched.", c=["elastomer"]),
    TRAP("el-tr1", r"**Elastic** means “returns when unloaded”; **Hookean** means “stress $\propto$ strain”. Rubber is elastic over a huge range but not Hookean. "
                   r"And rubber, which deforms more for a given load, is **less** elastic than steel in the physics sense.",
         "Elastic and Hookean differ: rubber is elastic but not Hookean, and less elastic than steel.", c=["elastomer"]),
    CHK("el-chk", [
        ("An elastomer is a material that:", ["breaks soon after its yield point", "can be stretched to large strains and still return",
                                              "obeys Hooke's law exactly over a wide range", "has no elastic region"], 1,
         "Rubber and aorta tissue: large elastic strains."),
        ("The stress–strain curve of the aorta tissue shows:", ["a long straight part", "no well-defined plastic region", "fracture just after the yield point",
                                                                "a constant slope"], 1, "Large elastic region, not linear, and no well-defined plastic region."),
    ]),
]

NOTE_84 = note("8.4", "600b8b2c-7f3f-494a-9738-0c57570a8505", "Stress-strain curve", [
    sub("testing", "eda69f5e-b787-4cd1-8f23-45d5bf8d1633", "Stress-Strain Testing and the Elastic Region", testing),
    sub("yielding", "9c10c112-b334-44b3-89d8-748d6a6a0ab5", "Yield Point and Permanent Plastic Deformation", yielding),
    sub("fracture", "6fab9462-b7de-406a-93c6-56efd4edc83f", "Ultimate Tensile Strength, Ductility, and Brittleness", fracture),
    sub("elastomers", "a0646646-c827-4c89-a07b-0d0860a7d58e", "Elastomers and Nonlinear Elastic Behaviour", elastomers),
], {
    "tensile-test": con("tt-p1", "Tensile test", "Force raised in steps; stress plotted against strain."),
    "proportional-region": con("tt-d1", "Proportional limit A", "Straight part O to A: Hooke's law; returns to O."),
    "yield": con("yd-d1", "Yield point B", "Elastic limit; stress = yield strength σ_y."),
    "permanent-set": con("yd-d2", "Permanent set", "Unloaded beyond B, the strain does not return to zero."),
    "uts": con("fr-d1", "Ultimate tensile strength", "Maximum stress, at D; fracture at E."),
    "ductile-brittle": con("fr-d2", "Ductile and brittle", "D and E far apart: ductile; close: brittle."),
    "elastomer": con("el-d1", "Elastomers", "Rubber, aorta tissue: large strains, not Hookean."),
}, [
    "O–A: straight, Hooke's law; A is the proportional limit.",
    "A–B: elastic but not linear; B = yield point (elastic limit), stress σ_y.",
    "Beyond B: plastic; unloading leaves a permanent set.",
    "D: ultimate tensile strength σ_u; E: fracture. D, E close = brittle; far apart = ductile.",
    "Elastomers (rubber, aorta tissue): large elastic strains, no Hooke's law region.",
])
