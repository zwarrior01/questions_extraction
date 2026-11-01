# Lessons (each became a rule in LUNA_RULES.md, a check, or an engine fix)

Pilot, Units and Measurement 2.1, 2.5, 2.13, 2.31, 2.32 (2026-11-01):
- The questions file had extraction errors: 2.13 option (b) is `a sin vt` (v = speed) in the book, not ν; 2.15 and 2.16 are MCQ II (several answers). GPT noticed both. Check the page image when GPT says the question looks wrong.
- A value found and rounded (A = 163.62 ≈ 164) must be used unrounded in later steps: engine fix (chain keeps the exact value for later, the rounded one for the answer check).
- Two substituted values side by side need ×: engine fix (`31.0 cm × π/6`).
- The last working step on a short page never finished: page fix (at the bottom of the page every line on screen comes in).
- Long MCQ options overflowed a phone: page fix (one column when an option does not fit; KaTeX's hidden copy kept inside scrollers).
- Figure numbers came out in metres for a cm question: `angle_measure` got a `unit` param; rule: figure numbers in the question's units.
- Luna put dimensions into `value`/`unit` of quantities with no number: rule.
- Luna stopped a sentence mid-word once: check (unfinished sentences fail).
- Luna wrote `{sub: {l: "16.2"}}` without units: rule (sub only with units, otherwise keep the teacher's line).
- Luna calls take about 10 s; one hung for 10 minutes: 3-minute timeout with one retry.
