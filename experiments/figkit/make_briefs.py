"""The briefs for the tools the question factory asked for (Solids pilot, 2026-11-13). Written by the reviewer:
what to draw, what never to draw, a proposed params schema and examples taken from the real questions.
python make_briefs.py -> briefs/<tool>.json"""
import json, os
V = {"type": "boolean", "desc": "false: show symbols only (L, m, θ) instead of the given numbers"}
B = {}

B["pulley_wire"] = dict(
    title="A wire or string over a fixed pulley with a load hanging from each end",
    use_when="A wire (elastic, e.g. steel) or a light string passing over a fixed smooth pulley with a load on each side: the tension is the same on both sides; each vertical portion stretches by TL/(AY). Elasticity (Solids 8.5.1), Atwood-type set-ups; the part over the pulley is not counted.",
    situations=["Solids B3.3: steel wire, d = 1.5 mm, over a smooth pulley, 6.0 kg on each end, vertical portions 0.80 m and 1.20 m: total extension."],
    must_show=["the support and the pulley with its bracket", "the wire over the pulley (it must wrap over the top of the wheel)", "the two vertical portions with their lengths (dimension lines beside them)", "a load on each end with its mass", "tension arrows (green, T) at the loads, optional", "dashed marks where the ends were before stretching when the wire is elastic (extension magnified)"],
    must_not_show=["the extension or any worked-out value", "numbers when values is false"],
    params={"L1": {"type": "number", "required": True, "min": 0.01, "desc": "length of the left vertical portion, m"},
            "L2": {"type": "number", "required": True, "min": 0.01, "desc": "length of the right vertical portion, m"},
            "m1": {"type": "number", "required": True, "min": 0, "desc": "mass on the left end, kg"},
            "m2": {"type": "number", "required": True, "min": 0, "desc": "mass on the right end, kg"},
            "d_mm": {"type": "number", "min": 0.01, "desc": "wire diameter, mm (shown when given)"},
            "material": {"type": "string", "desc": "wire material, e.g. steel (a name from the moduli table)"},
            "elastic": {"type": "boolean", "desc": "true (default): a wire that stretches, original end marks shown; false: a light inextensible string"},
            "tension": {"type": "boolean", "desc": "draw the tension arrows T on both sides (default true)"},
            "values": V},
    parts=["support", "pulley", "wire", "portion-1", "portion-2", "mass-1", "mass-2", "tension-1", "tension-2", "original"],
    examples=[{"name": "B3.3 question", "params": {"L1": 0.8, "L2": 1.2, "m1": 6, "m2": 6, "d_mm": 1.5, "material": "steel"}},
              {"name": "symbols only", "params": {"L1": 0.8, "L2": 1.2, "m1": 6, "m2": 6, "values": False}},
              {"name": "string, unequal", "params": {"L1": 1.0, "L2": 0.6, "m1": 2, "m2": 5, "elastic": False}}],
    similar_tools=["hanging_wires (a wire under a load, the original-end marks, magnify)", "pulley_blocks (pulleys and blocks)", "kit_demo panel 'pulley' (pulley, ropeOver, load)"],
    notes=["Draw the portions in proportion to L1 and L2 (scaled to the figure), so the longer portion looks longer.", "With unequal masses and a fixed pulley the system accelerates; the figure only draws, it does not need to show motion."])

B["wire_load_tests"] = dict(
    title="The same wire tested with two or three different loads, drawn side by side",
    use_when="One wire measured separately under different loads (Solids 8.5.1): its total length under each load, to find the natural length or Young's modulus from two readings. Not two wires: the same wire, separate tests.",
    situations=["Solids B6.1: the same wire is 1.230 m long under 300 N and 1.290 m under 900 N; find the natural length."],
    must_show=["2–3 panels side by side, each with the same support and the same wire (the same material and colour)", "the load in each panel (a force W or a mass)", "the measured total length in each panel as a dimension line", "a clear visual sign that the panels are separate tests (labels 'test 1', 'test 2' or a divider)"],
    must_not_show=["the natural length or the extension", "two wires hung one below the other"],
    params={"tests": {"type": "array", "required": True, "desc": "2–3 tests: {F (N) or m (kg), length (m, the measured total length)}"},
            "name": {"type": "string", "desc": "the wire's name or material, shown once"},
            "values": V},
    parts=["support", "wire-<n>", "load-<n>", "length-<n>"],
    examples=[{"name": "B6.1 question", "params": {"tests": [{"F": 300, "length": 1.23}, {"F": 900, "length": 1.29}]}},
              {"name": "three masses", "params": {"tests": [{"m": 1, "length": 2.002}, {"m": 2, "length": 2.004}, {"m": 3, "length": 2.006}], "name": "copper"}},
              {"name": "symbols only", "params": {"tests": [{"F": 300, "length": 1.23}, {"F": 900, "length": 1.29}], "values": False}}],
    similar_tools=["hanging_wires"],
    notes=["The longer measured length must look longer, but magnified: real differences are tiny; keep the same top and show the bottom ends at visibly different heights."])

B["oblique_section"] = dict(
    title="A bar under axial tension cut by an inclined plane: normal and tangential stress on the plane",
    use_when="Stress on an oblique section of a bar under axial load: the plane's normal makes θ with the bar axis; the force on the plane resolves into a normal part (F cos θ) and a tangential (shear) part (F sin θ); the plane's area is A/cos θ. JEE-level extension of Solids 8.2.",
    situations=["Solids B7.1: a bar of area 4.0 cm² carries 20 kN axial tension; a plane whose normal makes 30° with the axis: σ_n + τ."],
    must_show=["the bar with the axial forces F at both ends (pulling outwards)", "the inclined plane drawn across the bar (a dashed or shaded section)", "the plane's normal n and the angle θ between n and the bar axis", "the normal and tangential component arrows on the plane, with symbols (F_n, F_t or σ, τ)"],
    must_not_show=["the stresses' values", "numbers when values is false"],
    params={"F": {"type": "number", "required": True, "min": 0, "desc": "axial tensile force, N"},
            "A_cm2": {"type": "number", "min": 0, "desc": "cross-sectional area of the bar, cm² (shown when given)"},
            "theta": {"type": "number", "required": True, "min": 0, "max": 80, "desc": "angle between the plane's normal and the bar axis, degrees"},
            "components": {"type": "boolean", "desc": "draw the normal and tangential components on the plane (default true)"},
            "values": V},
    parts=["bar", "force-left", "force-right", "plane", "normal", "angle", "normal-part", "tangential-part"],
    examples=[{"name": "B7.1 question", "params": {"F": 20000, "A_cm2": 4, "theta": 30}},
              {"name": "45 degrees, symbols", "params": {"F": 20000, "theta": 45, "values": False}},
              {"name": "no components", "params": {"F": 5000, "theta": 20, "components": False}}],
    similar_tools=["stress_body (a body under stress)", "kit_demo panel 'bar' (bar, force, angleMark)"],
    notes=["θ = 0 is a cross-section square to the axis (no tangential part).", "Draw the plane's tilt from θ, so 45° looks like 45°."])

B["rotating_rod"] = dict(
    title="A rod spinning in a horizontal plane about an axis through its centre (or one end)",
    use_when="A rotating rod is stretched by the inward (centripetal) pull it needs: the tension is largest at the axis and zero at the free ends; a small element at distance r, thickness dr. JEE-level: extension of a rotating rod (Solids + circular motion).",
    situations=["Solids B7.2: a steel rod 1.20 m, 3.0 kg, spinning at 100 rad/s about a vertical axis through its centre: the increase in length."],
    must_show=["the rod seen from above, with the axis (a dot with a small circle or the axis line) at its centre or end", "the angular speed ω as a curved arrow", "an element at distance r from the axis, with r and dr marked", "outward arrows suggesting each half is stretched (optional: tension largest at the axis)"],
    must_not_show=["the extension or the tension values"],
    params={"L": {"type": "number", "required": True, "min": 0.01, "desc": "length of the rod, m"},
            "axis": {"type": "string", "enum": ["centre", "end"], "desc": "where the axis is (default centre)"},
            "omega": {"type": "number", "min": 0, "desc": "angular speed, rad/s (shown when given)"},
            "m": {"type": "number", "min": 0, "desc": "mass of the rod, kg (shown when given)"},
            "element": {"type": "boolean", "desc": "draw the element at r with dr (default true)"},
            "values": V},
    parts=["rod", "axis", "omega", "element", "r", "stretch"],
    examples=[{"name": "B7.2 question", "params": {"L": 1.2, "axis": "centre", "omega": 100, "m": 3}},
              {"name": "about one end", "params": {"L": 0.8, "axis": "end", "omega": 20}},
              {"name": "symbols only", "params": {"L": 1.2, "omega": 100, "values": False}}],
    similar_tools=["circular_motion", "rotating_objects", "kit_demo panel 'bar'"],
    notes=["A view from above: no gravity arrows.", "The element and r are measured from the axis."])

B["string_drop"] = dict(
    title="A mass falls on an elastic string (or onto a spring): release, taut and lowest positions",
    use_when="Energy with an elastic string or spring: a mass released from rest a height h above the point where the string becomes taut (or above a spring) falls, the string stretches to a maximum extension x where the mass stops for an instant. mg(h + x) = ½kx². Solids C1 (elastic energy), Work-Energy.",
    situations=["Solids C1.3: 0.50 kg on a slack elastic string, released 0.20 m above where the string becomes taut, k = 100 N/m: maximum extension."],
    must_show=["the fixed support and the string (slack at release: drawn wavy or looped)", "the mass at three positions: release, string just taut (natural length), lowest point (maximum extension); faded or dashed copies for the earlier positions", "h between release and taut positions, x between taut and lowest positions, as dimension lines"],
    must_not_show=["the value of x (the answer)", "numbers when values is false"],
    params={"h": {"type": "number", "required": True, "min": 0, "desc": "fall before the string becomes taut, m"},
            "L0": {"type": "number", "min": 0.01, "desc": "natural length of the string, m (shown when given)"},
            "m": {"type": "number", "min": 0, "desc": "mass, kg"},
            "k": {"type": "number", "min": 0, "desc": "force constant of the string, N/m (shown when given)"},
            "kind": {"type": "string", "enum": ["string", "spring"], "desc": "an elastic string hanging from a support, or a spring standing on the floor that the mass falls on (default string)"},
            "show": {"type": "string", "enum": ["all", "release", "taut", "lowest"], "desc": "which positions (default all)"},
            "values": V},
    parts=["support", "string", "mass-release", "mass-taut", "mass-lowest", "h", "x"],
    examples=[{"name": "C1.3 question", "params": {"h": 0.2, "m": 0.5, "k": 100}},
              {"name": "spring on the floor", "params": {"h": 0.5, "m": 2, "k": 400, "kind": "spring"}},
              {"name": "symbols only", "params": {"h": 0.2, "m": 0.5, "k": 100, "values": False}}],
    similar_tools=["spring_block", "free_fall_energy", "hanging_wires", "kit_demo (coil, load, dimension)"],
    notes=["x is not given (it is the answer): draw the lowest position at a sensible place and label it x, never a number."])

B["rods_between_plates"] = dict(
    title="Rods held between rigid walls or plates, side by side or end to end (thermal stress, composite bars)",
    use_when="Composite rods between rigid supports: rods in parallel between two plates share the load (same strain); rods end to end between two walls carry the same force (strains add up). Heating with expansion prevented gives thermal stress YαΔT. Solids C2 (thermal stress), composite bars.",
    situations=["Solids C2.2: steel (2.0 cm²) and aluminium (3.0 cm²) rods side by side between two rigid plates, heated 50 K, expansion prevented: α of aluminium from the total force."],
    must_show=["the two rigid supports (hatched)", "1–3 rods with their names and areas, side by side ('parallel') or end to end ('series')", "the temperature rise ΔT (a small heat sign or 'ΔT = 50 K')", "the forces the walls exert on the rods (compressive, arrows pointing into the rods), symbols only"],
    must_not_show=["the forces' values or the stress values", "numbers when values is false"],
    params={"arrangement": {"type": "string", "required": True, "enum": ["parallel", "series"], "desc": "side by side between two plates, or end to end between two walls"},
            "rods": {"type": "array", "required": True, "desc": "1–3 rods: {name, material or Y (GPa), A_cm2 (area, cm²), L (m, length, series only), alpha (per K, optional)}"},
            "dT": {"type": "number", "desc": "temperature rise, K (shown when given)"},
            "forces": {"type": "boolean", "desc": "draw the walls' compressive forces (default true)"},
            "values": V},
    parts=["wall-left", "wall-right", "rod-<n>", "force-<n>", "heat"],
    examples=[{"name": "C2.2 question", "params": {"arrangement": "parallel", "rods": [{"name": "steel", "material": "steel", "A_cm2": 2}, {"name": "aluminium", "material": "aluminium", "A_cm2": 3}], "dT": 50}},
              {"name": "series, two rods", "params": {"arrangement": "series", "rods": [{"name": "copper", "material": "copper", "A_cm2": 1, "L": 0.5}, {"name": "steel", "material": "steel", "A_cm2": 1, "L": 0.3}], "dT": 40}},
              {"name": "symbols only", "params": {"arrangement": "parallel", "rods": [{"name": "steel", "material": "steel", "A_cm2": 2}, {"name": "aluminium", "material": "aluminium", "A_cm2": 3}], "dT": 50, "values": False}}],
    similar_tools=["stress_body", "kit_demo (support, bar, force)"],
    notes=["Thicker rods (bigger area) drawn thicker.", "Use different fills or labels for different materials, from the palette."])

B["rod_end_load"] = dict(
    title="A rod or block fixed at one end, pulled at the other by an oblique force split into axial and shear parts",
    use_when="Deformation under an oblique force: the part of the force along the rod stretches it (longitudinal strain), the part along the end face shears it (shear strain). Solids 8.2 (longitudinal and shearing stress), concept questions on which kind of strain each part causes.",
    situations=["Solids E1.2: a rubber rod fixed at one end, its free end pulled by a force with an axial and a tangential component: which strains occur."],
    must_show=["the fixed end (hatched support) and the rod or block", "the applied force at the free end at angle θ to the axis", "its two components: along the axis and along the end face (dashed, with symbols)", "optional (deform: true): the stretched and sheared outline, dashed original shape"],
    must_not_show=["any statement about which strain occurs (that is the question)"],
    params={"theta": {"type": "number", "required": True, "min": 0, "max": 90, "desc": "angle of the force to the rod's axis, degrees"},
            "body": {"type": "string", "enum": ["rod", "block"], "desc": "a round rod or a rectangular block (default rod)"},
            "F": {"type": "number", "min": 0, "desc": "the force, N (shown when given)"},
            "components": {"type": "boolean", "desc": "draw the axial and tangential parts (default true)"},
            "deform": {"type": "boolean", "desc": "draw the deformed shape over the dashed original (default false)"},
            "values": V},
    parts=["support", "body", "force", "axial-part", "shear-part", "original", "deformed"],
    examples=[{"name": "E1.2 question", "params": {"theta": 35, "body": "rod"}},
              {"name": "block, deformed", "params": {"theta": 50, "body": "block", "deform": True}},
              {"name": "with value", "params": {"theta": 30, "F": 200, "values": True}}],
    similar_tools=["shear_slab", "stress_body", "kit_demo (support, bar, force, angleMark)"],
    notes=["Deformation exaggerated and labelled 'deformation magnified'."])

B["torsion_shaft"] = dict(
    title="A solid circular shaft fixed at one end and twisted at the other: twist angle and shear angle",
    use_when="Torsion of a shaft (shear modulus): a torque at the free end twists it through φ; a line drawn along the surface becomes a helix at shear angle θ = rφ/L; energy stored ½τφ. Solids 8.5.2 (shear modulus), JEE-level torsion.",
    situations=["Solids E1.3: a steel shaft, radius 2.0 mm, length 0.50 m, twisted through 0.10 rad, G = 8.0 × 10¹⁰ Pa: energy stored."],
    must_show=["the shaft as a cylinder fixed (hatched) at one end", "the torque at the free end (a curved arrow, τ)", "a surface line straight before (dashed) and slanted after (solid) the twist, with the shear angle θ", "the twist angle φ on the free end face, between two radii", "r and L marked"],
    must_not_show=["the energy or torque values worked out", "numbers when values is false"],
    params={"r_mm": {"type": "number", "required": True, "min": 0.01, "desc": "radius of the shaft, mm"},
            "L": {"type": "number", "required": True, "min": 0.01, "desc": "length of the shaft, m"},
            "phi": {"type": "number", "min": 0, "max": 1.5, "desc": "twist angle of the free end, rad (shown when given)"},
            "G_Pa": {"type": "number", "min": 0, "desc": "shear modulus, Pa (shown when given)"},
            "values": V},
    parts=["support", "shaft", "torque", "line-before", "line-after", "shear-angle", "twist-angle", "r", "L"],
    examples=[{"name": "E1.3 question", "params": {"r_mm": 2, "L": 0.5, "phi": 0.1, "G_Pa": 8e10}},
              {"name": "symbols only", "params": {"r_mm": 2, "L": 0.5, "phi": 0.1, "values": False}},
              {"name": "big twist", "params": {"r_mm": 10, "L": 1, "phi": 0.8}}],
    similar_tools=["shear_slab", "D.cylinder", "kit_demo (support, angleMark, arc)"],
    notes=["Exaggerate the twist so it can be seen (label 'twist magnified'); φ drawn on the end face as an angle between two radii."])

B["columns_compare"] = dict(
    title="Two to four columns under the same load: height, thickness and end shape compared (buckling)",
    use_when="Columns and pillars (Solids 8.6): a slender column (tall, thin) with rounded ends buckles sideways under a load a short thick column with distributed (flared) ends carries; compare columns by height, thickness and end type.",
    situations=["Solids F2.2: four columns of the same material and load (short/thick or long/slender, rounded or distributed ends): which buckles."],
    must_show=["2–4 columns standing on the same floor with the same load W on top (arrows)", "each column's height and thickness drawn to scale, its end type drawn (rounded or flared/distributed)", "a letter or name under each (P, Q, R, S)", "optional: a buckled (bowed) outline for a column marked buckled"],
    must_not_show=["which one buckles, unless the param says to draw it (questions never do)"],
    params={"columns": {"type": "array", "required": True, "desc": "2–4 columns: {name, h (relative height 0.3–1), w (relative thickness 0.05–0.3), ends: rounded | distributed | flat, buckled (bool)}"},
            "W": {"type": "boolean", "desc": "draw the same load arrow W on every column (default true)"}},
    parts=["floor", "column-<n>", "load-<n>", "name-<n>"],
    examples=[{"name": "F2.2 question", "params": {"columns": [{"name": "P", "h": 0.4, "w": 0.25, "ends": "distributed"}, {"name": "Q", "h": 0.4, "w": 0.25, "ends": "rounded"}, {"name": "R", "h": 1, "w": 0.08, "ends": "distributed"}, {"name": "S", "h": 1, "w": 0.08, "ends": "rounded"}]}},
              {"name": "two, one buckled", "params": {"columns": [{"name": "A", "h": 0.5, "w": 0.2, "ends": "flat"}, {"name": "B", "h": 1, "w": 0.06, "ends": "rounded", "buckled": True}]}}],
    similar_tools=["pillar (one pillar, rounded or distributed ends)", "beam_section"],
    notes=["No values on this figure: it is qualitative."])

B["mountain_pair"] = dict(
    title="Two mountains side by side (two planets or two rocks): height, density, g and the limit at the base",
    use_when="Comparing the highest possible mountains (Solids 8.6: h_max = σ/(ρg)) on two planets or of two rock types: each mountain with its g, rock density and the critical stress of its base.",
    situations=["Solids F3.1: planets P and Q with different σ, ρ and g: ratio of the greatest heights."],
    must_show=["two mountains side by side on their own ground lines, named (P, Q)", "under each: its g, ρ and σ (given values) or symbols", "the base region of each (the rock that fails)", "the height h of each as a dimension line, symbol only"],
    must_not_show=["h_max values or their ratio", "numbers when values is false"],
    params={"a": {"type": "object", "required": True, "desc": "first mountain: {name, sigma (critical stress, N/m²), rho (kg/m³), g (m/s²)}"},
            "b": {"type": "object", "required": True, "desc": "second mountain, the same fields"},
            "values": V},
    parts=["mountain-a", "mountain-b", "base-a", "base-b", "h-a", "h-b", "data-a", "data-b"],
    examples=[{"name": "F3.1 question", "params": {"a": {"name": "P", "sigma": 4.8e8, "rho": 3000, "g": 12}, "b": {"name": "Q", "sigma": 3.0e8, "rho": 2500, "g": 8}}},
              {"name": "symbols only", "params": {"a": {"name": "P", "sigma": 4.8e8, "rho": 3000, "g": 12}, "b": {"name": "Q", "sigma": 3.0e8, "rho": 2500, "g": 8}, "values": False}}],
    similar_tools=["mountain (one mountain growing until its base gives)"],
    notes=["The two heights may be drawn equal (the answer is their ratio): never draw them to the true h_max."])

for k, b in B.items():
    b = {"tool": k, "pack": "phys", "status": "open", **b}
    json.dump(b, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "briefs", k + ".json"), "w"), ensure_ascii=False, indent=1)
print(len(B), "briefs")
