# Figure requests

Problems found while writing notes with the figure tools. Codex (or anyone writing notes) adds entries; Claude fixes
the figure, ticks the entry and pushes to `main`. Format:

```
- [ ] <chapter_id> <fig_id> (<book_ref>): what is wrong or missing, and what the note needs it to show.
```

## Open

## Done

- [x] cfdcaeb3-6a9e-47f8-a52b-060540f3fa68 maths: `factor_tree` now accepts integers up to 999999999. The notes animate the main illustrated factorisation 32760 and the stated factorisation 123456789, with full written working retained. Fixed in origin/main and integrated into this chapter.
- [x] cfdcaeb3-6a9e-47f8-a52b-060540f3fa68 maths: `hcf_lcm` now accepts a third input `c`. Example 4 animates 6, 72 and 120 in three circles, giving HCF 6 and LCM 360. The written solution and the warning about the two-number product identity are retained. Fixed in origin/main and integrated into this chapter.
- [x] cfdcaeb3-6a9e-47f8-a52b-060540f3fa68 maths: the new `prime_proof` tool supports `square_divides` and `sqrt_irrational`. The notes now animate Theorem 1.2 using the previously factored integer 6 and prime 2, and the coprimality contradictions for the square roots of 2 and 3. All written proof steps remain present. Fixed in origin/main and integrated into this chapter.
