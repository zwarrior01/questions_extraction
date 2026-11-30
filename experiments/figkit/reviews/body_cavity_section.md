# body_cavity_section — author review

Reviewed the final `out/body_cavity_section/sheet.png` at 360 and 720 px, after the last check. Compared `kit_demo`, `hanging_wires` and `layered_section` sheets before drawing. Final check: **0 errors, 1 explained warning**, seven examples.

The following answers refer to the numbered questions in `REVIEW.md`. Each column is an individually inspected example; the default example is also the A3.2 brief example (identical params).

| Review question | A3.2 / default | Outer, narrow gut | Filled, wide gut | lining=outer | lining=filled | radius=22 | radius=34 |
|---|---|---|---|---|---|---|---|
| A1 Exact situation and params | yes | yes | yes | yes | yes | yes | yes |
| A2 Proportions follow params | yes | yes | yes | yes | yes | yes | yes |
| A3 Changes shown appropriately | yes | yes | yes | yes | yes | yes | yes |
| A4 Teacher-drawable and possible | yes | yes | yes | yes | yes | yes | yes |
| B5 Phone labels readable and located correctly | yes | yes | yes | yes | yes | yes | yes |
| B6 Labels clear of lines and other labels | yes | yes | yes | yes | yes | yes | yes |
| B7 Nothing cramped or clipped | yes | yes | yes | yes | yes | yes | yes |
| C8 No worked-out values | yes | yes | yes | yes | yes | yes | yes |
| C9 Symbols-only behaviour | yes | yes | yes | yes | yes | yes | yes |
| C10 No answer disclosed | yes | yes | yes | yes | yes | yes | yes |
| D11 Library typography, palette and lines | yes | yes | yes | yes | yes | yes | yes |
| D12 Calm and balanced composition | yes | yes | yes | yes | yes | yes | yes |
| E13 Sensible edge cases | yes | yes | yes | yes | yes | yes | yes |
| E14 Brief coverage | yes | yes | yes | yes | yes | yes | yes |
| Verdict | OK | OK | OK | OK | OK | OK | OK |

A1–A4: these are qualitative transverse sections, not scale anatomical reconstructions. The outer ring is ectoderm, the blue neutral tissue is mesoderm, and the inner yellow ring is endoderm. In the lined-space examples mesoderm occurs on both sides of X. In outer-only examples the gut has no mesodermal covering; in filled examples there is no intervening space and X is omitted. Changing gut radius changes the inner tissue boundaries and their leader endpoint. No deformation or before/after state is involved (A3).

B5–B7: all three external tissue labels have distinct leaders. The mesoderm label branches to its two occurrences in lined-space examples. The gut and X labels sit inside their respective spaces; no tissue boundary passes through them. The caption has bottom clearance.

C8–C10: the diagram supplies the observed tissue arrangement needed to interpret X; it never names a cavity type or phylum. It contains no numerical text, no computed value and no answer in its caption or parts key. This is a qualitative tool: `values` is unnecessary and the drawing remains symbolic for every example. It should not be used for a question asking students to identify a tissue whose name is already labelled.

Warning explanation: `gut_radius` is explicitly described in **SVG units**, a drawing coordinate rather than a biological measurement. Figkit's unit detector recognises physical units but not SVG units. Giving this schematic radius a physical unit would misrepresent it. The documented min/max values both render sensibly; leave the warning explained.

Kit requests: none.

Figkit issues: the physical-unit heuristic warns on a documented SVG-coordinate parameter. The pre-existing `layered_section` tool also reports label-size/clipping errors; it was inspected for comparison, is not used by this chapter, and was not modified.

Author verdict only: ready for independent figure review. Tool remains in `figures-lab.js`; no promotion performed.
