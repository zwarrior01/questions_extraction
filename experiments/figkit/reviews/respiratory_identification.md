# respiratory_identification — author review

Brief: `experiments/figkit/briefs/respiratory_identification.json`.
Final check: 0 errors, 0 warnings; both examples at 360 px and 720 px. Opened the final sheet after the last geometry change.

The tool adapts the existing `anatomy` and `gas_exchange_circuit` geometry. It crops the unused organ-label column, enlarges structure markers, removes unneeded text, and moves circuit marker 5 below its vessel with a short leader. It preserves anatomical geometry, flow directions and the target identities. No pressure values, structure names or answer outcomes are printed.

## Organs — example / A3.3 organ identification

1. Yes — the human airway branches into both lungs; marker 1 points to terminal alveolar clusters in the sectioned lung.
2. Yes — source geometry is translated, without nonuniform scaling or changed proportions.
3. Yes — this is a static identification view; no before/after state is required.
4. Yes — the familiar textbook schematic is preserved, including the diaphragm and pleural boundary.
5. Yes — marker 1 and the neutral caption are readable in the phone column.
6. Yes — the leader terminates at the alveolar cluster; the number is clear of the line.
7. Yes — framing retains all relevant anatomy with clear margins.
8. Yes — the only number is a structure identifier, not a calculated quantity.
9. Yes — there are no quantitative givens or numerical readouts; `values` is inapplicable.
10. Yes — neither “alveoli” nor its exchange function appears on the drawing.
11. Yes — biology colours and geometry remain those of the established library; the caption uses kit typography and palette.
12. Yes — the removed empty label column makes the object fill the frame, and there is only one leader.
13. Yes — both allowed enum values were checked; there are no dimensional min/max cases.
14. Yes — this covers the A3.3 identification request.

Verdict: OK.

## Circuit — C3.1 circulation identification

1. Yes — the alveolar capillary path connects to the heart and systemic circuit; vessel 3 returns from the lung to the heart.
2. Yes — scaling is uniform, preserving all source positions and arrows.
3. Yes — static circulation geometry is sufficient; no changing physiological state is asserted.
4. Yes — the lung–heart–tissue loop is the established textbook schematic, with opposite directions in its two pulmonary limbs.
5. Yes — the enlarged numbered markers and neutral caption are readable in the phone column.
6. Yes — marker 5 was moved clear of the systemic vessel and attached with a leader; the final check has no overlap warning.
7. Yes — arrows, markers, alveolar sac, heart and tissue cells remain in frame, with top and bottom margins.
8. Yes — there are no partial pressures, saturation values or computed results.
9. Yes — only identifiers are numbered; no physical numerical values are present.
10. Yes — identifying the vessel and recalling its blood-gas pair remain the student's work.
11. Yes — source biological colours and arrows are preserved; kit typography supplies the caption.
12. Yes — removing small gas labels makes the circuit calm and readable.
13. Yes — both allowed views validate and draw, and the missing required view is rejected.
14. Yes — this covers the C3.1 pulmonary-vein question and retains the source marker numbering.

Verdict: OK.

## Kit requests

None. The adapter deliberately depends on the existing biology geometry rather than duplicating its anatomical model.

## Figkit issues and dependencies

The original `gas_exchange_circuit` check reports tiny phone text and incomplete parameter metadata. Number-only/label-free biology views can also trigger a Caveat-not-loaded error when their surviving text uses Inter or no text remains. These existing tools were not edited. The new adapter's visible kit captions load the correct handwriting font, and its own check is clean.

Reviewer handoff: the tool remains in `figures-lab.js`; it has not been promoted. Both base biology tools must remain registered when this adapter is loaded, as they already are in the factory and figkit harness.
