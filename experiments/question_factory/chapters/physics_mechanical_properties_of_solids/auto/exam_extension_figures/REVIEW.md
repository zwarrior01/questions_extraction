# Exam extension figure review — 2026-11-14

Inspected the five new question figures at 360 px and 720 px after their final drawing changes. Actual specs, screenshots and the unmodified figkit harness output are in this directory. No new figure tool was written.

| Question | Review |
|---|---|
| A1.3 | Axially loaded bar, oblique section and separate normal-angle inset. Normal is at 60° to the axis, matching the stem; no calculated section stress or force component is printed. The tool expresses 600 N as 0.6 kN correctly. Labels are clear and inside the frame. |
| B5.3 | Equal-height supports, symmetric cord, given full span and vertical sag. The circle is attached to the midpoint; the geometry uses half-span 1.2 m and sag 0.50 m in proportion. Only given mass and dimensions appear. Set values true because these given dimensions are intentionally shown. |
| D8.3 | One circular wire fixed at the bottom and twisted at its free end. Distinct free-end twist φ and surface shear θ, original dashed line and twisted solid line. The given L, r and φ are shown, while the requested strain is absent. Magnification is explicitly labelled. |
| D8.5 | Two coaxial rods with fixed remote ends, a 1:2 length ratio, equal radii, and a projected couple arrow at the junction. The given torque and radius are labelled, with no junction rotation or inferred restoring couple. This is an axial schematic, not a drawing of two blocks. No label overlaps or clipping. |
| E1.3 | The same established torsion drawing in symbols-only mode: r, L, φ and the unknown surface angle. Given example numbers and computed energy are hidden. Nothing selects an energy expression. |

All labels are readable at phone width, with the smallest text in these figures above 10 px. The two final contact sheets were visually inspected; the added projected couple was also inspected at 720 px. There are no harness errors. The generic lab_setup tool’s default outline on the junction point initially triggered a literal-colour warning; specifying its palette-aware stroke removed it. The final harness reports zero errors and zero warnings for all ten width-specific drawings. Geometry, boundary conditions, force/couple directions, and distinctions between the angular quantities agree with the questions. No calculated answer is present in a drawing.

Verdict: OK for all five examples. No library changes, new-tool approval or kit requests are needed.
