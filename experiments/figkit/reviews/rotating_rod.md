# rotating_rod review

Final sheet opened and inspected at 360 and 720 px, with the bundled handwriting font.
2 check rounds. Final: 0 errors, 0 warnings.

Columns below are the fourteen questions in REVIEW.md; answers apply at both widths.

| Example | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| example | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| about one end | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| symbols only | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| L=0.01 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| axis=end | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| omega=0 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| m=0 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| element=true | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| element=false | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |

## Inspection and fixes

Compared with circular_motion, rotating_objects and kit_demo's bar panel. This
is a top view: no gravity vector. The ring/dot is at the rod centre or precisely
its left end. The element lies within the rod; r starts at that selected axis,
and dr spans the element. The neutral rod and element follow the house style.
The short/long length limits remain readable. The straight rod is an instantaneous
configuration, not a before/after deformation plot; optional blue end arrows
indicate outward displacement qualitatively, not applied outward forces or a
computed extension. At ω=0 they and the rotation arrow vanish. Round 1: no to 1
for m=0 (stretch arrows on a massless rod); round 2 removes those arrows too.
Only symbolic geometry and given values appear. Symbols occur once in their
appropriate positions, without a corner list.

## kit requests

None; local sampled arc uses the kit's arrow marker.

## figkit issues

Reference tools had pre-existing extreme-case label findings and were left
unchanged. No warnings or check changes for this tool.


## Warning disposition

None.

## Reviewer (Claude), 2026-11-13

Approved as made. View from above, axis, ω, element at r with dr, outward stretch arrows; about-one-end case right.
