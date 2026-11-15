# Figure requests

Problems found while writing notes with the figure tools. Codex (or anyone writing notes) adds entries; Claude fixes
the figure, ticks the entry and pushes to `main`. Format:

```
- [ ] <chapter_id> <fig_id> (<book_ref>): what is wrong or missing, and what the note needs it to show.
```

## Open



## Done
- [x] eb003ad4-1a17-4bdf-a66a-661c02ed2417 maths (roots): Section 3.3 uses the square root of characteristic X-ray frequency in Moseley’s relation with atomic number. No root tool or source numerical data is available; retain the relation in words/notation rather than inventing a frequency example or figure.  -> done 2026-10-31: `sci_notation`, `decimal_column`, `square_root` (figures-sci.js) and the equation_steps decimal fix; unit-only conversions remain plain.
- [x] eb003ad4-1a17-4bdf-a66a-661c02ed2417 maths (scientific notation and units): Section 3.7 gives atomic size as about 1.2 angstrom = 1.2 × 10^-10 m; the two radius examples retain pm labels. Powers of ten and unit-only conversions/labels have no moving tool. The actual 198 ÷ 2 = 99 and 256 ÷ 2 = 128 divisions are animated. No logarithm calculation occurs in the source examples.  -> done 2026-10-31: `sci_notation`, `decimal_column`, `square_root` (figures-sci.js) and the equation_steps decimal fix; unit-only conversions remain plain.
- [x] 74482fa9-7501-42fb-b013-6ca5ea25bb09 maths (powers of ten and units): animate scientific-notation scaling in the oxygen ppm calculation and Examples 1.4, 1.11 and 1.13, including unit conversion. Scaled integer long division is animated; powers, unit labels and rounding remain written. No logarithm or root calculation occurs in these examples.  -> done 2026-10-31: `sci_notation`, `decimal_column`, `square_root` (figures-sci.js) and the equation_steps decimal fix; unit-only conversions remain plain.
- [x] 74482fa9-7501-42fb-b013-6ca5ea25bb09 maths (decimal addition/subtraction): animate total moles and complementary mole fractions (1.1), pressure differences and sums (1.5–1.6), temperature changes (1.7–1.9), and $1-i$ / $i-1$ / $1-\alpha$ (1.12–1.13). These decimal additions/subtractions currently remain written beside the animated products, quotients and symbolic rearrangements.  -> done 2026-10-31: `sci_notation`, `decimal_column`, `square_root` (figures-sci.js) and the equation_steps decimal fix; unit-only conversions remain plain.
- [x] 74482fa9-7501-42fb-b013-6ca5ea25bb09 equation_steps (decimal parsing): `0.52 × 0.1` is parsed as factors `0.520` and `1`, giving `0.52`; `0.125/0.450` makes no moves. The parser removes multiplication signs before tokenising. The builders use scaled integer long division and `double_line` with the source operands instead. Please preserve boundaries between numeric factors and support decimal fraction cancellation before using this engine for direct decimal arithmetic.  -> done 2026-10-31 (eqmotion.js): the parser keeps factors apart and decimal fractions are scaled to whole numbers first.

- [ ] 947d3c10-b14d-41c0-a23c-59db601bf2be maths: Example 6.11 needs a unit-conversion picture for rpm to radians per second, including the factors $2\pi$ radians per revolution and 60 seconds per minute.
- [ ] 947d3c10-b14d-41c0-a23c-59db601bf2be phy11-06-table-6-2 (Table 6.2): the rotational work row says $W=\tau d\theta$; it needs $dW=\tau d\theta$ to match the differential relation taught in the section.
- [ ] 947d3c10-b14d-41c0-a23c-59db601bf2be maths: Example 6.12 needs a unit-conversion picture for $20\ \mathrm{cm}=0.20\ \mathrm m$.
- [ ] 947d3c10-b14d-41c0-a23c-59db601bf2be maths (Example 6.8): show the conversion of lengths in centimetres into metres for the moment equation.
- [ ] 947d3c10-b14d-41c0-a23c-59db601bf2be maths (Example 6.9): show the inverse tangent used for the direction of the floor reaction and arithmetic with the exact radical in the wall reaction.
