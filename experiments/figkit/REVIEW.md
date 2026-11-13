# Reviewing a figure tool

Open `out/<tool>/sheet.png` (every example at 360 px and 720 px). Answer every question below for every
example, in `reviews/<tool>.md`, as "yes", or "no: what is wrong" followed by the fix you made. Look at the
picture while you answer; do not answer from the code. The reviewer (Claude) answers the same list.

## A. Is it the situation? (the physics)
1. Does the drawing show exactly the brief's situation and the example's params (count the objects; which
   end is fixed; which way each force acts; what hangs from what)?
2. Are lengths and angles in proportion to the params (a longer portion looks longer, 30° looks like 30°)?
3. Is every change (stretch, twist, bend) drawn as before (dashed) and after (solid), visible, and labelled?
4. Would a teacher draw it this way on the board? Is anything physically impossible (a rope beside the
   pulley, a load floating, a force from nowhere)?

## B. Can a student read it on a phone? (the 360 px column)
5. Is every label readable and next to the thing it names?
6. Is no label touching another label or crossing a line?
7. Is nothing important tiny, cramped or cut off at the edge?

## C. Does it give nothing away?
8. Is no worked-out value written on it (only given values and symbols)?
9. With values false, are there only symbols?
10. Does nothing on it point to the answer of a question that would use it?

## D. Does it look like the library?
11. Put it beside `kit_demo` and `hanging_wires`: same line widths, same handwriting, same palette meanings?
12. Is it calm: no clutter, balanced, the main object in the middle, the frame filled?

## E. Does it hold for every case?
13. Do the edge-case examples (min/max params) still look sensible, not broken or absurd?
14. Does it cover every example and situation in the brief?

## Verdict
For each example: OK, or what is still wrong. At the end: "kit requests" (a general piece the kit should have)
and "figkit issues" (a check that was wrong).
