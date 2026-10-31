Commit: 281ea9addaa9ed1817c9573c072cd8b57fab3451

# Solutions round 3 — wording of rebuilt examples

Continued `codex/rework-chem12-solutions` from `d1baa89`. Read `04_review.md`, `05_task.md` and `LESSONS.md` (including lessons 8–12) from `origin/main` at `25faec9`. Scope: Class 12 Solutions only. No figure, bank, shared code, spec or database changes. No other chapter was changed.

The first-line hash identifies the implementation commit. A following report-only commit records that hash, as accepted in lesson 12.

## Changes

- Removed every generated “Using $n$, …” line. Each calculation now has one written line followed by its existing picture. Intermediate products required by separate pictures have their own lines; the previous duplicate working is removed.
- Written lines use the requested precision: oxygen mass fraction `5.83 × 10^-6`, glycol moles `0.322`, and chloroform moles `0.2134`. No written step contains an ellipsis or repeating-decimal expansion. The pictures retain their existing digits.
- Every division whose operands were rescaled explains the common power-of-ten multiplier. Examples include `33.15/0.195 = 33150/195`, `4554/79.2 = 45540/792`, `122/241.98 = 12200/24198`, and `74.5/2 = 745/20`. Mantissa calculations explicitly restore the factor afterward.
- Computations precede final statements: oxygen ppm is calculated in step 2 before the existing model answer; temperature changes follow their products; protein molar mass follows its mantissa division; the dissociation constant follows its numerator and quotient.

## What stayed unchanged

15 example blocks and 66 pictures. A structural comparison against `d1baa89` verifies identical picture order, tools, operands, parameters, captions and all 66 `in` links. Each picture still has an `out` link; its target is updated where necessary to the rounded value now written in the line. The `solved_example` builder checks that every link finds its written source and destination.

All questions, Asked lines, answer models and every non-example note field are unchanged. This includes the 11 textbook figures and their part links, MCQs, explanatory text and chapter metadata. Topics 1.1 and 1.5 are byte-for-byte unchanged. The checker-generated manifest timestamp was restored to avoid an unrelated change.

Builder consistency correction: `t13.py` contained a “nearly saturated solution” sentence that was absent from the previously committed generated note. Removed that latent sentence so rebuilding does not introduce a non-example text change. The generated saturation definition remains exactly as it was in `d1baa89`. All other builder changes are in `examples.py`.

Example 1.5 uses `0.2134` in the first division as requested by `05_task.md`, then retains `0.213` and `0.47` at the precision used by the unchanged `213/683` picture. The written total identifies that retained precision. Example 1.11 still preserves the printed-answer/arithmetic distinction from the previous round; no constant or result was changed.

## Before/after — oxygen ppm

### Before

```text
The mass fraction is $6\times10^{-3}/1030=5.83\times10^{-6}$.
Using $1030$, write the scaled mass ratio: $\frac{6}{1030000}=0.000005\ldots$.
Multiply by $10^6$: oxygen concentration is about **5.8 mass ppm**.
Using $1030$, after multiplying by one million, the ppm value is: $\frac{6000}{1030}=5.825242\ldots$.
```

### After

```text
Multiply numerator and denominator by 1000 to remove the decimal in the oxygen mass: $\dfrac{6\times10^{-3}}{1030}=\dfrac{6}{1030000}\approx5.83\times10^{-6}$.
$\text{Mass ppm}=\dfrac{6\times10^{-3}}{1030}\times10^6=\dfrac{6000}{1030}\approx5.8$.
```

The answer-bearing “Multiply by 10^6” sentence previously preceded its generated division line. The revised working calculates the mass fraction, then ppm; the unchanged model answer follows both pictures.

## Before/after — Example 1.12

### Before

```text
First numerator product: $4.9\times 1000=4900$.
Complete numerator: $4900\times 2=9800$.
Denominator: $25\times 1.62=40.5$.
$M_{\rm apparent}=1000(4.9)(2)/(25\times1.62)=241.98\,\mathrm{g\,mol^{-1}}$.
Using $9800$, apparent molar mass in grams per mole: $\frac{980000}{4050}=241.975308\ldots$.
$i=M_{\rm normal}/M_{\rm apparent}=122/241.98\approx0.504$.
Using $122$, factor from the retained rounded molar mass: $\frac{12200}{24198}=0.504173\ldots$.
For $2C_6H_5COOH\rightleftharpoons(C_6H_5COOH)_2$, start from one mole of acid and let the associated fraction be $\alpha$. Monomer remaining is $1-\alpha$ mol; dimer formed is $\alpha/2$ mol.
Total particle amount is $(1-\alpha)+\alpha/2=1-\alpha/2$, so $i=1-\alpha/2$.
$\alpha=2(1-i)=2(1-0.504)=0.992$. About 99.2% of the acid molecules associate.
$1-0.504=0.496$. Multiply $i=1-\alpha/2$ by two to get $2i=2-\alpha$. With $a=\alpha$, $a=2-2i$.
Associated fraction: $2\times 0.496=0.992$.
```

### After

```text
$4.9\times1000=4900$.
$4900\times2=9800$.
$25\times1.62=40.5$.
Multiply numerator and denominator by 100 so the divisor is a whole number: $M_{\rm apparent}=\dfrac{9800}{40.5}=\dfrac{980000}{4050}\approx241.98\,\mathrm{g\,mol^{-1}}$.
Multiply numerator and denominator by 100 so the divisor is a whole number: $i=\dfrac{122}{241.98}=\dfrac{12200}{24198}\approx0.504$.
For $2C_6H_5COOH\rightleftharpoons(C_6H_5COOH)_2$, start from one mole of acid and let the associated fraction be $\alpha$. Monomer remaining is $1-\alpha$ mol; dimer formed is $\alpha/2$ mol.
Total particle amount is $(1-\alpha)+\alpha/2=1-\alpha/2$, so $i=1-\alpha/2$.
Multiplying $i=1-\alpha/2$ by two gives $2i=2-\alpha$. With $a=\alpha$, $a=2-2i$.
$1-i=1-0.504=0.496$, so $\alpha=2\times0.496=0.992$.
```

The duplicate apparent-mass and factor lines are replaced by single lines that show the original ratio, its explicitly rescaled integer ratio and the rounded value before the same picture. Particle-balance reasoning and the final association percentage are preserved.

## Validation

Commands:

```sh
python experiments/notes_gen/claude_notes/chem12_ch1/run.py
python experiments/notes_gen/claude_notes/check_chapter.py 74482fa9-7501-42fb-b013-6ca5ea25bb09 --fix
```

All 15 `solved_example` blocks built successfully, including schema, maths frames, step/block limits and `in`/`out` checks. A separate comparison confirmed:

```text
PASS: 15 examples; 66 picture specs, captions and in links unchanged; all out links target the revised written values. No Using or ellipsis in step lines, no repeated step lines. Questions, answer models and every non-example field unchanged.
```

At 390 × 844, the five topics containing examples (1.2, 1.3, 1.4, 1.6, 1.7) each stayed at 390 px document width. All 15 examples mounted with all 66 pictures. No JavaScript, KaTeX or motion-rendering errors appeared. Inspected the oxygen-ppm full working at phone width; it shows the scientific-notation line and the explicitly scaled divisions.

## Checker output (verbatim)

```text
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.1 Types of Solutions: 1 subtopics, 7 blocks, 0 figures, 2 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.2 Expressing Concentration of Solutions: 1 subtopics, 22 blocks, 0 figures, 2 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.3 Solubility: 2 subtopics, 22 blocks, 2 figures, 4 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.4 Vapour Pressure of Liquid Solutions: 3 subtopics, 24 blocks, 3 figures, 6 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.5 Ideal and Non- ideal Solutions: 2 subtopics, 17 blocks, 1 figures, 4 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.6 Colligative Properties and Determination of Molar Mass: 5 subtopics, 50 blocks, 5 figures, 10 MCQs, problems: none
   keyword check skipped: 'NoneType' object has no attribute 'group'
1.7 Abnormal Molar Masses: 1 subtopics, 13 blocks, 0 figures, 2 MCQs, problems: none
7 notes, 0 problems
```

The checker reports `7 notes, 0 problems`; the PDF keyword scan is still skipped seven times because of the previously documented direct-PDF URL handling. No shared fix was attempted in this wording-only round. The previous manual keyword table remains in `02_report.md`; it was not rerun or claimed as a new automated pass.

Stopped after this wording round and `06_report.md`. No database write or deployment.
