# Set 2 figure review — 2026-11-14

Inspected all 17 question figures at 360 and 720 px using the existing figkit harness and bundled handwriting fonts. The six contact sheets show the complete set. For C1.1/C2.1, `updated_graphs.png` and the corresponding individual screenshots supersede their earlier sheet images; `report.json` contains the final measurements.

- A1.3: correct plane–axis angle, opposite pulls and area; no normal-stress value or force-resolution formula is shown.
- B1.2: separate tests of the same wire, with lengths explicitly magnified; symbols match the precise stem readings.
- B3.1/B3.2: correct wire order, lengths, diameters/areas and loads. Junction and bottom masses remain distinct.
- B4.1/B4.2: fixed outer supports and correct rod count, unequal geometry and material data. Requested force is symbolic.
- B5.1/B5.3: correct circular-motion instant and symmetric cord geometry. Tension/extension answers are absent.
- C1.1: percentage strain axis and MPa stress axis are legible; the line ends at 0.10% and 80 MPa. Sparse ticks remove the former axis-caption overlap. No modulus is printed.
- C1.2: K has both the larger initial slope and larger peak stress, independently visible.
- C2.1: proportional/elastic limits, peak and fracture remain distinct; unloading after the elastic limit illustrates permanent set. The incorrect claim concerns fracture stress exceeding the peak.
- C4.1: four common-scale force–extension lines retain clear labels; the least slope belongs to the thinnest wire.
- D1.1: force is parallel to the loaded top face; width/height and thickness agree with the stem, with original and displaced outlines.
- D8.3/E1.3: clamped end, end rotation, radius and surface-line deformation are clear. D8.3’s radius is half its stated diameter; neither requested shear angle nor stored energy is numerically displayed. E1.3 depicts the final twist φ.
- D8.5: equal rod lengths, unequal radii in a 1:2 ratio, two fixed remote ends and a junction couple agree with the question. Junction rotation is not given.
- F2.1: end supports, central loading, breadth, depth and span agree with the beam-sag comparison; only symbols are shown.

The updated graphs and all three added torsion figures have zero harness problems at both widths. Existing library limitations are unchanged: `vertical_circle` has a warning where label A contacts its point/circle; `shear_slab` has an 8.1 px footer at phone width; `beam_bending` has several 7.4–8.9 px explanatory/inset labels and a 9.4 px depth label. The mechanisms and main quantities remain readable, and necessary dimensions are also in the stems. These protected library tools were not modified. The inherited `inclined_plane_axis` tool remains in the lab for reviewer promotion; the question factory and solution review use the supported lab-enabled mode.

No new figure tool was authored. No requested answer is disclosed. No new kit request; the library typography limitations above remain the outstanding library issues.
