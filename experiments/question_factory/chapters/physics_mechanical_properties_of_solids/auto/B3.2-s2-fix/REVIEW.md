# B3.2-s2 figure correction

Replaced the hanging_wires illustration with the existing lab_setup tool. Visually inspected sheet.png at 360 px and 720 px after the final change.

- Fixed support, upper wire, tray at the junction, lower wire and bottom object match the stem.
- Wire lengths are proportional (165:105 = 1.10:0.70). The drawing is a schematic; no displacement or calculated extension is shown.
- Distinct labels show L₁ = 1.10 m, L₂ = 0.70 m, Tray: m₁ = 1.5 kg, and Object: m₂ = 2.5 kg; both given areas are also shown.
- All text is readable, separated and inside the frame; no stray diameter label remains.
- Only given values appear. The original statement, options, key and numerical plan are unchanged.
- The unmodified figkit harness reports zero problems at both widths in report.json. Explicitly loaded the bundled Caveat and Kalam fonts before measurement; the harness otherwise flags unloaded Caveat for this Kalam-based apparatus tool.

Verdict: OK. No new figure tool or library change was needed.
