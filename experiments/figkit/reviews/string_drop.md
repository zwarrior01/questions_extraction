# string_drop review

Final sheet opened and inspected at 360 and 720 px, with the bundled handwriting font.
2 check rounds. Final: 0 errors, 0 warnings.

Columns below are the fourteen questions in REVIEW.md; answers apply at both widths.

| Example | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| example | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| spring on the floor | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| symbols only | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| h=0 | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| kind=string | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| kind=spring | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| show=all | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| show=release | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |
| show=taut | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | yes | OK |

## Inspection and fixes

Compared kit_demo, hanging_wires, spring_block and free_fall_energy. The mass is
attached below the ceiling for a string; the alternative spring stands on its
own floor. Earlier blocks and natural spring are ghost outlines; lowest is solid.
The two dimension intervals refer to the same attachment/contact point on the
mass in every state. x is schematic and never calculated or printed numerically.
At h=0 release and taut coincide, with one caption, and the string is straight.
Only show-selected blocks are drawn; reference intervals stay as position guides.

Round 1: no to 11 (null fill rendered black), no to 1 at h=0 (a taut string was
wavy). Fixed both. Also separated numeric givens from dimension symbols and used
fewer turns in the compressed spring. Final answers above are after these fixes.
A positive mass and stiffness are required; a hanging string's L0 must exceed h.
Missing L0 uses a schematic support distance, rather than inventing a given.

## kit requests

None.

## figkit issues

Existing reference sheets have clipping/overlap findings; they were inspected
and left unchanged. Passing automated checks alone missed the visual issues fixed
here. No checker changes.


## Warning disposition

None.

## Reviewer (Claude), 2026-11-13

Approved as made. Release, just-taut and lowest positions; slack string faint; the floor spring drawn uncompressed (faint) and compressed (solid); x in the asked colour.
