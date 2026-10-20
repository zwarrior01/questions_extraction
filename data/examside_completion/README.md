# Exam-wise extraction completeness

Report prepared 21 October 2026 (India), from the saved extraction checkpoint and
its independent raw-index audit. Each native question is counted once using its
English record: 88,837 questions, rather than 128,277 rows including translations.

- Open `index.html` in a browser for the offline interactive scorecard. Select an
  exam or search by name; hover over percentages for numerator/denominator counts.
- `scorecard.png` and `scorecard.pdf` show all 26 exam categories.
- `neet-jee.png` highlights the three main exams discussed in the conversation.
- `metrics.json` preserves all numerators and denominators.

## Meaning of 100%

Question-list capture is saved English native IDs divided by the native IDs in
retrieved chapter/paper indexes. Both totals are 88,837 and the earlier audit found
zero missing references or stem mismatches. This establishes coverage of those
lists. **Whole-website coverage remains unknown**: 190 discovered page URLs returned
HTTP 404 twice and may represent extra questions or obsolete/duplicate links.

Options measure MCQs with at least two stored choices divided by MCQs (80,558 /
80,558). Numerical/subjective questions are excluded. Four English MCQs have a
choice count other than four; this statistic does not assume every question must
have four options or independently establish that every source choice is correct.

Answer keys measure explicit stored keys / collected questions (29,027 / 88,837 =
32.7%). Explanations measure nonempty explanation text excluding the source's
no-explanation placeholder (79,785 / 88,837 = 89.8%). Presence does not verify
mathematical correctness. Unresolved keys were not guessed, even when explanation
text may imply an answer.

Chapter metadata is present in 88,484 / 88,837 questions (99.6%). Exam, subject,
paper, year, source URL and original question HTML are present in all English
records. Finer topic/subtopic classification was not independently created.

Image URLs occur in 17,460 English questions. Those counts include images in
questions, options or explanations; they are not missing-image counts. Inline
SVG/formulas are retained in the archive, but **external image files downloaded =
0%**. Referenced external images still require their source URLs to work. No
whole-source image completeness/availability percentage has been established.

Earliest/latest years shown in the interactive view describe saved records, not
proof of every paper/year between them. Percentages are rounded; a ratio below
100% is never intentionally displayed as complete.

The original dataset remains unchanged. CSV SHA-256:
`6ab078212fbc0e7324f9dd921dfe883f264fd69ae9677cdf4f7e171b75952181`.
