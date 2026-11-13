# wire_load_tests review

Final sheet opened and inspected at 360 and 720 px, with the bundled handwriting font.
1 check rounds. Final: 0 errors, 0 warnings.

Columns below are the fourteen questions in REVIEW.md; answers apply at both widths.

| Example | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| example | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| three masses | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| symbols only | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| values=true | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |

## Inspection

Compared with hanging_wires. The same wire and support recur in two or three
separate panels; dashed dividers and test headings prevent interpreting them as
wires in series. Force loads point down, mass loads hang from hooks, and each
length dimension starts at the support and ends at its wire endpoint. Longer
measured lengths visibly end lower; the differences are explicitly magnified.
The three close measurements retain 2.002, 2.004 and 2.006 m with giv (not rounded
to 2.00). No natural length, extrapolation or extension is supplied. In symbols
mode the redundant numeric caption row is absent. Equal measured lengths would
share an endpoint level. There is no deformation-history state to invent for
question 3: these are independent measured configurations.

## kit requests

None.

## figkit issues

No new false positives. The checker does not vary nested arrays; the provided
three-mass example was inspected as well as the two force tests.


## Warning disposition

None.

## Reviewer (Claude), 2026-11-13

Approved as made. 'Same wire · separate tests' in separate panels (the session-1 mistake of two wires in series is avoided); lengths visibly different, magnified.
