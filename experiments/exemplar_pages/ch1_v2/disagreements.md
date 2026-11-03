# Chapter 1 v2 — disagreements and qualifications

The source question text is preserved as found on `claude/solution-studio` and all original answer-baseline fields are retained from `gpt/exemplar-um-procedures`. No answers have been silently overwritten.

## Disagreements
1. **2.13 (source key: c):** The excerpt `y = a sin vt` is dimensionally invalid if v is velocity (vt has dimensions length). If this glyph is really Greek ν denoting frequency, νt is dimensionless and (b) becomes valid. The PDF/source glyph merits human inspection. (c) is invalid because both amplitude a/T and argument t/a have wrong dimensions.
2. **2.15 (source key: d):** In addition to angular momentum (d), angular impulse (b) has dimensions of torque × time = M L² T⁻¹ and matches Planck's constant. Marking only d omits an equally valid answer.
3. **2.16 (source key: b):** Gravitational constant G (b) is valid, but an electron mass (a) or proton mass (d) also provides a third independent dimensional basis together with h and c. Electric charge e (c) introduces a new electric dimension not expressible in MLT without an extra convention. The key b is incomplete if the prompt is multiple-answer.
4. **2.44 (source result: 931.5 MeV):** The numbers printed in the problem, 1 u = 1.67 × 10⁻²⁷ kg, c = 3 × 10⁸ m/s, and 1 MeV = 1.6 × 10⁻¹³ J, yield exactly 939.375 MeV, not 931.5 MeV. The intended value 931.5 MeV follows from using high-precision constants (~931.4941). The page gives the baseline answer and separately flags the rounding inconsistency.

## Additional limitations
- **2.5:** 163.62 cm² central area is exact for printed values; area uncertainty 2.63 cm² assumes an error of ±0.1 cm in each input. That premise is unstated in the problem.
- **2.33:** Ω ≈ A/r² = 0.04 sr is a small-surface approximation; exact finite-patch geometry requires its shape and orientation.
- **2.35:** Dispersion of repeat times permits estimating the repeatability/precision but **not absolute accuracy** in the absence of a true/accepted period.
- **2.43:** Mars diameter ≈ 6000 km and 1 AU ≈ 150 million km are approximate and make the 27.5′ result approximate.

## Arithmetic verification
Run `python3 verify_exact.py`. It verifies 66 numeric/rounding/dimensional assertions using Python stdlib exact rationals, decimal arithmetic and integer exponent triples. These checks do not replace manual physics review or guarantee that an ambiguous source glyph is transcribed correctly.
