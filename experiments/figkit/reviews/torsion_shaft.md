# torsion_shaft review

Inspected the final official sheet and the supplemental sheet at both 360 and
720 px. Compared with shear_slab, kit_demo and hanging_wires. Four check rounds.
Final checks: 0 errors, 1 explained warning. Columns are the numbered questions
in REVIEW.md, answered for both widths.

| Example | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| example | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| symbols only | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| big twist | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| r_mm=0.01 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| L=0.01 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| phi=0 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| phi=1.5 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| values=true | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| values=false | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| tiny given angle | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| symbolic twist, modulus absent | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| small given modulus | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |

## Physics and changes from inspection

The lower end is fixed; the free upper cross-section rotates in the direction
of the applied curved torque arrow. A material line on the visible surface is
straight/dashed before and a projected helix/blue after. Its fixed endpoint does
not move. The end-view inset repeats the same angular displacement as the
projected free face, with two radii and a φ arc. The developed-surface detail
shows θ between the original axial direction and the displaced line.

The radius is enlarged, and the angles are magnified, explicitly labelled;
these are illustrative sketches, not scale measurements of r/L or θ. Length,
radius and twist each change the corresponding geometry; a longer shaft is
longer, a thicker shaft wider, and larger φ turns the radius further. The shear
detail responds to rφ/L without writing its numeric answer. Axial/radial layout
scales are independent for readability. At zero twist the radii and material
lines coincide, the arc collapses, and no torque arrow is drawn. Zero G is
refused as incompatible with a solid elastic shaft; no material modulus is
invented when absent. G converted from Pa to GPa is still a given, not a result.

Round 1 inspection: φ's label was too far from its arc (no to 5); round 2 added
a leader along the angle bisector and separated the two inset captions. The
upper limit now remains a true 1.5 rad instead of being reduced by a visual cap.
Round 3 checked a 10⁻⁶ rad given angle, omitted φ/G, and a 1 Pa given modulus;
giv preserves their scientific notation rather than rounding to zero. Round 4
rechecked the official brief and all its edge examples after the last change.
All table answers are from these final sheets.

## Warning disposition

`params.phi: the desc does not name a unit`: false positive. The description
already says rad, which is the correct unit. The checker recognises deg/° but
omits rad. No warning was suppressed and no checker was changed.

## kit requests

None; a local sampled elliptical curved arrow supplies the torque. The existing
cylinder helper supplies the shaft itself.

## figkit issues

Add rad to the recognised unit words. Existing shear_slab has tiny footer text
and a clipped extreme thickness caption; it was a reference and left unchanged.

## Reviewer (Claude), 2026-11-13

Approved. The textbook torsion picture, with the twist direction matching the torque. Reviewer fixes: the last note touched the bottom edge with the real handwriting font (Codex's machine could not load it, so it measured a fallback font; the fonts are now bundled with figkit); 'free-end view' moved above its circle so each caption heads its own panel; with values false the corner list of bare symbols is no longer drawn (they are already on the drawing).
