# Figure requests

Problems found while writing notes with the figure tools. Codex (or anyone writing notes) adds entries; Claude fixes
the figure, ticks the entry and pushes to `main`. Format:

```
- [ ] <chapter_id> <fig_id> (<book_ref>): what is wrong or missing, and what the note needs it to show.
```

## Open

- [ ] MIPL_Q008 (Exemplar 4.8), `path_limit` degenerate acceleration view: for a straight path and equal directed velocity arrows, the acceleration mode still draws a nonzero-looking Δv arrow. Please handle zero velocity difference explicitly. Nearest existing view used in the solution: `path_limit` in `velocity` mode for the straight-path counterexample; acceleration mode is retained only for the curved case.

- [ ] MIPL_Q005 (Exemplar 4.5), symbolic projectile figure: `projectile` requires a numerical launch speed, but the question supplies only a range and two angles. Accept a symbolic speed or the supplied range/angle without inventing speed or gravity values. Nearest existing tool used: `vector_diagram` for the two launch directions; the range is derived with `trig_value` and `ratio_tape`, with doubled angles computed by the shared equation engine. This request is for the physical picture, not a new trigonometry tool.
- [ ] MIPL_Q009 / MIPL_Q010 (Exemplar 4.9–4.10), symbolic vector-identity maths: animate expansion of |A+B|² into scalar products and nested cross/scalar triple products under A+B+C=0. Existing `dot_product` and `cross_product` draw numerical pairs but do not prove these symbolic identities. Nearest tools used for 4.10: scalar `eq` blocks and `algebra_tiles` after explicitly naming the scalar terms. Question 4.9 is held for a malformed source option; no key was guessed.



## Done
- [x] Physics/chemistry maths `trig_value` and `unit_convert`: exact special-angle trigonometry (including inverse, signs by quadrant) and dimensional-analysis conversion with cancellation. Implemented in `frontend/notes/figures-sci.js` on `chatgpt/sci-tools-trig-units`; no changes to prior tools.
- [x] eb003ad4-1a17-4bdf-a66a-661c02ed2417 maths (roots): Section 3.3 uses the square root of characteristic X-ray frequency in Moseley’s relation with atomic number. No root tool or source numerical data is available; retain the relation in words/notation rather than inventing a frequency example or figure.  -> done 2026-10-31: `sci_notation`, `decimal_column`, `square_root` (figures-sci.js) and the equation_steps decimal fix; unit-only conversions remain plain.
- [x] eb003ad4-1a17-4bdf-a66a-661c02ed2417 maths (scientific notation and units): Section 3.7 gives atomic size as about 1.2 angstrom = 1.2 × 10^-10 m; the two radius examples retain pm labels. Powers of ten and unit-only conversions/labels have no moving tool. The actual 198 ÷ 2 = 99 and 256 ÷ 2 = 128 divisions are animated. No logarithm calculation occurs in the source examples.  -> done 2026-10-31: `sci_notation`, `decimal_column`, `square_root` (figures-sci.js) and the equation_steps decimal fix; unit-only conversions remain plain.
- [x] 74482fa9-7501-42fb-b013-6ca5ea25bb09 maths (powers of ten and units): animate scientific-notation scaling in the oxygen ppm calculation and Examples 1.4, 1.11 and 1.13, including unit conversion. Scaled integer long division is animated; powers, unit labels and rounding remain written. No logarithm or root calculation occurs in these examples.  -> done 2026-10-31: `sci_notation`, `decimal_column`, `square_root` (figures-sci.js) and the equation_steps decimal fix; unit-only conversions remain plain.
- [x] 74482fa9-7501-42fb-b013-6ca5ea25bb09 maths (decimal addition/subtraction): animate total moles and complementary mole fractions (1.1), pressure differences and sums (1.5–1.6), temperature changes (1.7–1.9), and $1-i$ / $i-1$ / $1-\alpha$ (1.12–1.13). These decimal additions/subtractions currently remain written beside the animated products, quotients and symbolic rearrangements.  -> done 2026-10-31: `sci_notation`, `decimal_column`, `square_root` (figures-sci.js) and the equation_steps decimal fix; unit-only conversions remain plain.
- [x] 74482fa9-7501-42fb-b013-6ca5ea25bb09 equation_steps (decimal parsing): `0.52 × 0.1` is parsed as factors `0.520` and `1`, giving `0.52`; `0.125/0.450` makes no moves. The parser removes multiplication signs before tokenising. The builders use scaled integer long division and `double_line` with the source operands instead. Please preserve boundaries between numeric factors and support decimal fraction cancellation before using this engine for direct decimal arithmetic.  -> done 2026-10-31 (eqmotion.js): the parser keeps factors apart and decimal fractions are scaled to whole numbers first.
