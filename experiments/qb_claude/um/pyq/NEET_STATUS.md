# NEET UG past questions: sources and checks (2026-10-16)

NTA publishes NEET (UG) answer keys but not the question papers. As the owner asked, the booklets were taken from
a third-party archive: docs.aglasem.com, which hosts scans of the NTA test booklets (English, one code per year).
Only the question text is used; no third-party solutions or answers. Answers come from NTA keys where they exist.

| Year | Booklet code | Key | Units and Measurement questions |
|---|---|---|---|
| 2018 | AA | none found on NTA's site | 2 |
| 2019 (5 May) | P1 | none found | 2 |
| 2019 (20 May, Odisha) | F1 | none found | 1 |
| 2020 | E1 | none found | 4 |
| 2021 | M4 | NTA final key (archive) | 3 |
| 2022 | R6 | NTA final key (archive) | 4 |
| 2023 | G6 | none found | 2 |
| 2024 | S6 | not found on NTA's site (the 2024 key was on exams.nta.ac.in) | 3 |
| 2025 | 45 | NTA final key | 3 |
| 2026 (3 May) | 11 | NTA provisional key only (a re-exam followed; its final key covers codes 50-80) | 3 |

27 questions; 13 carry an NTA answer (10 final, 3 provisional), 14 are independently derived (two blind solves
agree) and flagged for expert review.

## Checks that the key belongs to the booklet (owner's request)

1. Every Units and Measurement question with a key was solved without the key and compared: 12 of 13 agree. The exception is
   2026 code 11 Q.14 (key: option 2, 7.6; ours: option 4, 7.7 by the two-significant-figure rule).
2. Booklet alignment: for each keyed booklet, 8 other physics questions spread through the paper were solved
   blind and compared with the key for the identified code (`raw/alignment_neet_keys.json`): 32 of 32 agree. With
   the numbering shifted by one question either way, agreement drops to 0-4 of 8, so a wrong code or a skipped
   question would show. (2022: code R1 also fits 6 of 8, but R6 fits 8 of 8 and is printed on the pages.)
3. 2026 Q.14: the neighbouring questions on the same page (Q.13, Q.16, Q.17) agree with the key, so the mismatch
   is the provisional key, not the mapping. Flagged for an expert decision.

## Other notes

- Exam dates are not printed in the booklets; dates are from the public NEET schedule (2026: from the key).
- Every NEET record carries the flag `paper_from_third_party_archive`: compare with a second copy before use.
- The 2026 code-11 key was read by hand from the scanned provisional key (physics Q1-45 only).
