# Class 10 Real Numbers — review

Only Real Numbers (`cfdcaeb3-6a9e-47f8-a52b-060540f3fa68`) was written. Work stops after this chapter for review. The branch is `codex/notes-math10-real-numbers`, with `origin/main` merged through `323064d`.

[Read the text edition](NOTES.md) · [JSON notes](../) · [Phone screenshots](screenshots/) · [Validation output](validation.txt) · [Browser checks](browser-checks.json) · [Source-chunk audit](coverage-audit.json)

| Topic | Preserved subtopic | Blocks | Maths figures | MCQs | Explain prompts | Reported problems |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1.1 Introduction | Introduction | 7 | 0 | 2 | 1 | 0 |
| 1.2 The Fundamental Theorem of Arithmetic | The Fundamental Theorem of Arithmetic | 25 | 5 | 2 | 1 | 0 |
| 1.3 Revisiting Irrational Numbers | Revisiting Irrational Numbers | 24 | 5 | 2 | 1 | 0 |
| **Total** | **3 subtopics** | **56** | **10** | **6** | **3** | **0** |

The notes use `class10-cbse`. All given topic/subtopic IDs, keys and names are preserved. Each subtopic ends with exactly one check containing two MCQs and a four-point explain prompt, has a list or table, and defines two to four concepts. The nine worked-example blocks include all seven numbered examples plus the two larger factorisations. Both the prime-square argument and the square-root-of-two proof are written step by step; the former is collapsed as further detail, matching the source's examination-focus annotation.

## Maths tools and phone review

Each maths figure has `at: 0` and uses numbers from the teaching text. There are no invented practice numbers or figure-part links. Multiplication uses `×`/`\times`, never a multiplication dot.

- `factor_tree`: the main illustrated factorisation 32760, with successive smallest-prime splits and the final $2^3\times3^2\times5\times7\times13$.
- `factor_tree`: 123456789, ending with $3^2\times3607\times3803$. Alternate splitting was tested for both trees.
- `hcf_lcm`: Example 2, 6 and 20; computed HCF 2 and LCM 60.
- `hcf_lcm`: Example 3, 96 and 404; computed HCF 4 and LCM 9696.
- `hcf_lcm`: Example 4, with `a: 6, b: 72, c: 120`; computed three-number HCF 6 and LCM 360. The third-number slider was tested.
- `prime_proof`: Theorem 1.2, `show: square_divides, a: 6, p: 2`, using the previously factored source integer 6 to illustrate the general result.
- `prime_proof`: the square-root-of-two proof, `show: sqrt_irrational, n: 2`.
- `prime_proof`: the square-root-of-three proof, `show: sqrt_irrational, n: 3`.
- `equation_steps`: Example 6's assumed equation `5 - x = a/b`, explicitly defining `x` as the square root of 3.
- `equation_steps`: Example 7's assumed equation `3x = a/b`, explicitly defining `x` as the square root of 2.

The equation animations explain the rearrangements, while the written arguments explain rationality and contradiction. They do not claim that an algebra animation proves irrationality by itself.

All three pages were opened in Chromium at **390 × 844 px**, using the current frontend with `frontend/shared/` available and `src=files`. All remained 390 px wide, with no KaTeX errors or JavaScript page errors. All ten Play bars advanced, changed their drawings, and reached different completed states. Every available numerical slider and the alternate factor-tree split changed its drawing. Full-page and viewport screenshots are included per topic. The long prime-divisor list was split into shorter spans for phone readability; no content was removed.

## Validation and coverage limits

The **unmodified** `check_chapter.py <chapter_id> --fix` reports **3 notes, 0 problems**. Structure, figures, parameters, maths markup, completeness/depth routines and the maths-specific link exemption ran. The checker nevertheless prints a **skipped PDF keyword scan** for each topic: its PDF helper cannot interpret this source URL and raises `NoneType ... group`. Thus, zero reported problems does not mean original printed bold/italic typography was independently verified. The shared checker was not edited locally; its upstream addition recognising `prime_proof` was received with the requested merge.

All **15 stored chunks** are accounted for: **12 teaching chunks** map to the explanatory blocks listed in `coverage-audit.json`; **3 untagged chunks** contain exercises or a duplicate summary. Exercises were excluded, and the summary repeats ideas already taught. No distinct untagged teaching section needed relocation. Sources are the dumped teaching text only; the stored prose is condensed, not a verbatim transcription preserving all page typography.

Independent deterministic arithmetic checks verified the larger factor products, primality of 3607 and 3803, all stated HCF/LCM results, and the two three-number identities on the source's triple (6, 72, 120). Tool computations agreed with the corresponding written examples. No paid/model API was used for writing or verification.

## Source decisions

- The source dump falls back to tagged chunks, as expected for this Class 10 edition. Its metadata helper incorrectly falls back to Class 11; the authored metadata correctly identifies **Class 10 Mathematics**. Database taxonomy and shared helpers were not edited.
- The source has **three instructional topics**. Euclid's algorithm and denominator/decimal-expansion connections appear only in a retained introductory preview. These were acknowledged without fabricating additional sections, algorithm examples, or a decimal-expansion theorem absent from the supplied edition.
- The complete factorisation of **32760** is written, including all intermediate quotients. The **123456789** factorisation is verified, including the primality checks requested in the source.
- The historical box's reference to “Theorem 1.2” was not repeated for the Fundamental Theorem of Arithmetic, which is numbered **Theorem 1.1** here. Its Euclid/Gauss credit and historical details are retained.
- The reader-note box's “Example 8” cross-reference was not repeated; the three-number example is **Example 4** in this edition.
- The source's blanket three-number product inequality is not universally valid. The notes accurately state that the two-number HCF–LCM product identity does **not automatically extend to three numbers**, retain Example 4's unequal products, and preserve both valid three-number identities. They do not falsely claim equality is impossible for every triple.
- Square-root-of-five applications remain a preview/exercise reference; no excluded exercise was converted into a new worked section.

## Resolved tool requests

All three requests were moved from Open to **Done** in `experiments/notes_gen/FIGURE_REQUESTS.md` after receiving the upstream fixes and using them in the notes:

1. `factor_tree` now supports values up to 999999999; both 32760 and 123456789 have their own animated trees.
2. `hcf_lcm` now supports `c`; Example 4 shows all three numbers simultaneously.
3. `prime_proof` now illustrates Theorem 1.2 and the coprimality contradictions for both square roots. The complete written proofs remain present.

Completed-state images of all ten figures are included in `screenshots/`, in addition to the full-page and phone-viewport screenshots.

No local edits were made to figure code, figure banks, shared application code or specifications. The requested merge brings their upstream fixes onto this branch. No database rows were inserted, updated or deleted; nothing was deployed or pushed to `main`. The notes changes relative to the merged `origin/main` contain only this chapter's builder modules, chapter data/review assets, and the figure-request entries. The owner reviews before any publication or further chapter work.
