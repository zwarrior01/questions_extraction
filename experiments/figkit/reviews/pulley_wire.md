# pulley_wire review

Inspected the final sheet at 360 and 720 px after round 3. Compared it with
kit_demo, hanging_wires and pulley_blocks sheets. Final check: 0 errors, 0 warnings.

The columns are the numbered questions in REVIEW.md; each answer applies at both
widths. For question 3, the inextensible and zero-tension cases correctly have no
stretch; original end levels coincide with current wire ends in the latter.

| Example | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| example | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| symbols only | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| string, unequal | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| L1=0.01 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| L2=0.01 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| m1=0 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| m2=0 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| d_mm=0.01 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| elastic=true | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |

## Changes from inspection

Round 1: no to 7, 12 and 13 for extreme length ratios: an exactly scaled tall
layout was unwieldy. Round 2 retained a common length scale but reduced pulley
radius for short portions, keeping the loads clear of the rim. The short load's
caption crossed the other wire: no to 6. Round 3 moved that caption outward.
All answers above are from the final sheet.

The original lengths share a scale; the two small extensions are exaggerated
separately, explicitly labelled on the drawing. They are qualitative, not measured
answers. A short rigid hook connects each wire end to its load. A zero endpoint
mass is the ideal massless-load limit, so no tension/stretch arrows are drawn.
Unknown elastic material properties are deliberately not invented or computed.

## kit requests

None.

## figkit issues

The line-through-label check missed a caption crossing the other vertical rope
path in round 2; visual inspection caught it. Existing pulley_blocks has baseline
errors; it was used as a visual reference only and was not modified.

## Reviewer (Claude), 2026-11-13

Approved. Situation, proportions, tensions and the magnified stretch are right. Reviewer fix: the wheel's radius was tied to the shorter portion (a 1 cm portion shrank the wheel to a dot); the wheel is now fixed and a very short portion keeps a visible length.
