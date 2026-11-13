# rod_end_load review

Final sheet opened and inspected at 360 and 720 px, with the bundled handwriting font.
4 check rounds. Final: 0 errors, 0 warnings.

Columns below are the fourteen questions in REVIEW.md; answers apply at both widths.

| Example | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| example | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| block, deformed | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| with value | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| symbols only, deformed rod | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| pure shear, deformed block | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| pure axial, deformed rod | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| theta=0 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| theta=90 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| body=block | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| F=0 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| components=true | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| components=false | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |

## Inspection and fixes

Compared with shear_slab, stress_body and kit_demo. The floor fixes the lower end;
the load acts at the free-end centre. Its head-to-tail dashed component triangle
sums to F. θ is measured from the original vertical axis, including the pure
axial and pure transverse limits. Neither component is assigned a number or a
strain name. Default figures reveal no strain answer. Only deform=true overlays
the displaced outline on the original dashed body, with ΔL/Δx and a magnification
note. The base remains fixed. At F=0 no force or deformation is invented.

Round 1 official cases passed. Supplemental cases (symbols-only deformed rod,
pure shear deformed block, pure axial deformed rod) exposed overlapping Δx and
F⊥ labels: no to 6. Round 3 moved the dimension but put its label on its own
line; round 4 separates the dimension and caption, fixing all findings. The final
sheet contains original examples plus those supplemental cases. All answers
above refer to that sheet; zero components/deformations are omitted correctly.

## kit requests

None.

## figkit issues

The six-edge-example limit omits values=false for this parameter ordering, so
it was explicitly tested in an additional brief copy outside the checkout.


## Warning disposition

None.

## Reviewer (Claude), 2026-11-13

Approved as made (the degree spacing fixed in the kit). Components F∥ and F⊥, and the deformed block over its dashed outline.
