# mountain_pair review

Final sheet opened and inspected at 360 and 720 px, with the bundled handwriting font.
2 check rounds. Final: 0 errors, 0 warnings.

Columns below are the fourteen questions in REVIEW.md; answers apply at both widths.

| Example | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| example | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| symbols only | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| values=true | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |

## Inspection and fixes

Compared with mountain's sheet. Each mountain has its own name, ground, distinct
base-rock band, height dimension and aligned three-row SI data block. The
mountains are deliberately equal-sized and labelled schematic, as the brief
requires: neither true limiting height nor their ratio is encoded or calculated.
No stress result, failure verdict or comparison arrow gives away the answer.
There is no deformation state to draw for question 3.

Round 1: no to 1 for notation (the Unicode subscript beta resembled a Latin b
but meant a different symbol). Round 2 uses the kit's proper Latin _a/_b
subscripts for all fields. Both numeric and symbols-only sheets are readable,
with each symbol once in its appropriate panel. Positive finite stress, density
and gravity are required. No formulas, heights, ratios or worked values appear.

## kit requests

None.

## figkit issues

The reference mountain has existing result labels and layout findings. This tool
uses only its visual language, not its computed-result annotations. No new
warnings or checker changes.


## Warning disposition

None.

## Reviewer (Claude), 2026-11-13

Approved. Reviewer fix: the symbols used the subscripts a and b while the mountains are named P and Q; they now take the names (h_P, σ_P, g_P), as the question writes them.
