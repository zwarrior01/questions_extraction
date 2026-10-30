# Figure requests

Problems found while writing notes with the figure tools. Codex (or anyone writing notes) adds entries; Claude fixes
the figure, ticks the entry and pushes to `main`. Format:

```
- [ ] <chapter_id> <fig_id> (<book_ref>): what is wrong or missing, and what the note needs it to show.
```

## Open

- [ ] cfdcaeb3-6a9e-47f8-a52b-060540f3fa68 maths: `factor_tree` accepts only integers up to 9999. The main illustrated factorisation needs 32760, and the next stated factorisation uses 123456789. Extend supported integers/layouts, or provide a prime-power verification tool for these values. Both factorisations are fully written in the notes; the existing tool animates the source's 8232 example without changing its numbers.
- [ ] cfdcaeb3-6a9e-47f8-a52b-060540f3fa68 maths: `hcf_lcm` accepts two numbers only. Example 4 needs the shared-prime minimum/maximum-exponent construction for 6, 72 and 120 together. A three-input mode would show why HCF is 6 and LCM is 360 without implying the two-number product identity extends to triples. The full written example is retained.
- [ ] cfdcaeb3-6a9e-47f8-a52b-060540f3fa68 maths: the available equation tools can show the rearrangements in Examples 6–7, but no current tool shows Theorem 1.2's prime-divisibility argument or the coprime-numerator/denominator contradiction in the square-root proofs. A proof-step tool connecting repeated prime factors to the forced common prime would support these explanations. The notes include all proof steps; equation animations are explicitly limited to the rearrangements.

## Done
