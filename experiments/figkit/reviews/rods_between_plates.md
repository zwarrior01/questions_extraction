# rods_between_plates review

Inspected the final official sheet at 360/720 px and the supplemental sheet
(one/three rods, custom modulus/coefficient, zero heating and series symbols).
Compared with stress_body and kit_demo. Four check rounds; final official and
supplemental checks each had 0 errors and 0 warnings. Columns are REVIEW.md
questions, answered for both widths. Question 3: expansion is prevented, so
before/after lengths coincide; inventing deformation would be incorrect.

| Example | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| example | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| series, two rods | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| symbols only | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| forces=true | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| forces=false | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| values=true | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| one rod, modulus and expansion coefficient | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| three series rods | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| three parallel rods | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| series symbols | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |

## Changes from inspection

Added geometric dimension marks for series lengths, proportional thicknesses
(square root of area), one-to-three-rod validation and callouts for each series
segment. Separate label rows keep optional Y and α readable. The supplemental
custom-coefficient example initially showed α rounded to zero: no to 1. Fixed
its display by expressing the given coefficient in × 10⁻⁶ K⁻¹; it now correctly
shows 12 × 10⁻⁶ K⁻¹. All table answers are after that fix. Boundary arrows act
into the rods; series rods have a common symbolic F. At ΔT=0 no thermal force
arrows are shown. Names/areas remain beside the corresponding rods, with
leaders for series; series lengths and cross-section widths follow the inputs.

## kit requests

A given-value formatter that preserves small coefficients without manual unit
rescaling would be useful (given with 0.000012 K⁻¹ otherwise writes zero).

## figkit issues

Array fields are not automatically varied; supplemental examples checked one
and three rods and custom properties. stress_body has existing book-mode label
overlap and warnings; used only as a visual reference and left unchanged.

## Reviewer (Claude), 2026-11-13

Approved. Compressive reactions, thickness from area, series lengths are right. Reviewer fix: the rods were filled with the palette's 'v' (blue: the asked thing) and 'amber' (a second object); materials now use neutral fills.
