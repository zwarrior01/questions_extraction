# columns_compare review

Final sheet opened and inspected at 360 and 720 px, with the bundled handwriting font.
2 check rounds. Final: 0 errors, 1 warnings.

Columns below are the fourteen questions in REVIEW.md; answers apply at both widths.

| Example | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| example | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| two, one buckled | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| three columns, size limits | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| W=true | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| W=false | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |

## Inspection

Compared with pillar and beam_section. The columns share one floor and identical
W arrows. Height is 220h and waist thickness 120w in every panel, without
renormalising each column. Rounded ends, flared distributed ends and flat ends
are physically distinct, with their contacts at the same ground level. No
column is marked or bowed unless buckled=true; that case retains the original
dashed outline beneath the bowed solid outline. Names sit directly below their
columns and loads start immediately above the corresponding top contact.

The supplemental three-column case covers h=0.3/1 and w=0.05/0.3, all three end
shapes, and a distributed-end bowed column. It and both brief examples were
inspected at both widths. No predicted buckling result or numeric data appears.
There is no numeric-values mode because the brief is explicitly qualitative.

## kit requests

None. The local sampled outlines implement the end profiles and optional bow.

## figkit issues

The missing-values warning is a false positive for this qualitative tool: the
numbers in params are only geometry, and no numeric measurements are printed.
Adding a values control would change nothing. Existing reference-tool warnings
and numeric result readouts were not copied or modified.


## Warning disposition

- no "values" param: a question must be able to show symbols instead of numbers (values: false); use D.VALUES

## Reviewer (Claude), 2026-11-13

Approved as made. Its one warning (no values switch) was right to explain: the figure prints no numbers; figkit now drops that warning for figures without numbers.
