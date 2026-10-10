# Complete solution with variable colours

After finishing Guided Solve, or submitting a correct On your own answer, the student sees the answer plus a full solution: given values, the requested quantity, other unknowns at the start, and numbered formula → substitution → result lines.

- Green: a value known at that calculation.
- Red: the quantity being found in that calculation.
- Yellow: another unknown quantity.

An intermediate result becomes green when it is used in a later calculation. For example, the vertical launch component is red while it is found, then green inside the flight-time formula. The worked-step reveal uses the same colouring. Equations wrap between equality signs on small screens. Decision questions receive their supplied explanations and correct choices after completion.

The recap is absent before completion and after an incorrect independent submission. It uses supplied plan text and values; no physics is calculated in the browser, and no question payload or grading rule changes. All 124 packages and hashes are identical to the previous dry run; old saved plans still reopen. No new blueprint version is needed for this renderer-only addition.

The independent checks, 291 rendered math expressions, 42 Python tests, 42 Node tests and 11 browser checks pass. Browser coverage includes completion, changing known/target colours, independent wrong-answer non-disclosure, saved completed-plan reopening, phone width and dark theme. One caption expectation was corrected and that test rerun. No paid calls, live migration, database write or deploy. Phase 2 remains paused.

Screenshots: [desktop](solution-desktop.png), [phone](solution-phone.png), [dark phone](solution-phone-dark.png).

On the VPS, pull `pilot/qb-database-practice` and refresh http://localhost:8015/notes/case-guided.html through the existing tunnel.
