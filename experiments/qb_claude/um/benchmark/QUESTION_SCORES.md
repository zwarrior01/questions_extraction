# Question-by-question scores

Mean of the two blind reviewers (A: Claude Opus, B: Claude Sonnet). Q = quality composite, D = estimated difficulty, C1-C10 as in RUBRIC.md, fit = reviewer A / B labels for JEE Main, JEE Advanced, NEET (f = fits, e = too easy, h = too hard, o = off pattern). Full evidence text per criterion is in results.json; both reviewers' raw scores in question_scores.csv.

| Source | Group | Topic | Type | Q | D | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 | Category (A/B) | Fit A | Fit B | Answers | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| um19 | original | - | single | 2.93 | 2.0 | 2 | 2 | 2 | 2 | 2 | 3.5 | 4.5 | 3.5 | 3.5 | 3 | routi/routi | fef | eef | ok | solution: correct_but_incomplete |
| t1-01 | original | T1 | single | 2.29 | 1.0 | 1.5 | 1 | 1 | 1 | 1 | 2.5 | 5 | 2.5 | 4 | 2.5 | routi/routi | eee | eee | ok |  |
| t1-02 | original | T1 | numerical | 2.08 | 1.0 | 1 | 1 | 1 | 1 | 1 |  | 4.5 | 3 | 3.5 | 2 | routi/routi | eef | eee | ok |  |
| t1-03 | original | T1 | assertion_reason | 2.71 | 1.0 | 2 | 2 | 1 | 1.5 | 1.5 | 3 | 4.5 | 3 | 3.5 | 3 | routi/routi | eef | eoe | ok |  |
| t1-04 | original | T1 | multi | 2.21 | 1.0 | 1 | 1 | 1 | 1 | 1 | 3 | 4.5 | 2.5 | 5 | 2.5 | routi/routi | eef | eee | ok |  |
| t1-05 | original | T1 | single | 2.79 | 1.5 | 2 | 2 | 2 | 2 | 2 | 3 | 4.5 | 3 | 3.5 | 3 | routi/routi | eef | eef | ok |  |
| t2-01 | original | T2 | single | 2.36 | 1.0 | 1 | 1 | 1 | 1 | 1 | 3 | 5 | 3 | 4 | 2.5 | routi/routi | eef | eef | ok |  |
| t2-02 | original | T2 | match_list | 2.21 | 1.0 | 1 | 1 | 1 | 1 | 1 | 2 | 5 | 3.5 | 4 | 2 | routi/routi | eef | eee | ok |  |
| t2-03 | original | T2 | numerical | 2.42 | 1.5 | 2 | 1.5 | 2 | 1.5 | 2 |  | 4 | 2.5 | 3 | 2.5 | routi/routi | eee | eeo | ok |  |
| t2-04 | original | T2 | statements | 3.17 | 2.0 | 3 | 2 | 2 | 2 | 2 | 3 | 4.5 | 4 | 4.5 | 3.5 | routi/routi | fef | fef | ok |  |
| t2-05 | original | T2 | numerical | 2.08 | 1.0 | 1 | 1.5 | 1 | 1.5 | 1 |  | 5 | 2 | 3 | 2 | routi/routi | eee | eee | ok |  |
| t2-06 | original | T2 | numerical | 2.08 | 1.0 | 1 | 1 | 1 | 1 | 1.5 |  | 4.5 | 2.5 | 3 | 2 | routi/routi | eee | eee | ok |  |
| t2-07 | original | T2 | multi | 2.07 | 1.0 | 1 | 1 | 1 | 1.5 | 1 | 2.5 | 4.5 | 2.5 | 3.5 | 2 | routi/routi | eef | eee | ok |  |
| t3-01 | original | T3 | single | 2.92 | 2.0 | 2.5 | 2 | 2 | 2 | 3 | 3.5 | 3 | 3 | 5 | 3.5 | routi/routi | eef | eef | ok |  |
| t3-02 | original | T3 | multi | 2.93 | 2.5 | 2.5 | 2.5 | 2.5 | 3 | 2.5 | 3 | 3.5 | 3 | 4 | 3.5 | routi/appli | oeo | fof | ok |  |
| t3-03 | original | T3 | numerical | 2.5 | 1.5 | 2 | 2 | 2 | 2 | 2 |  | 4 | 2.5 | 3.5 | 2.5 | routi/routi | eef | eeo | ok |  |
| t3-04 | original | T3 | single | 2.5 | 1.0 | 2 | 1 | 1.5 | 1 | 1 | 3.5 | 4 | 3 | 3.5 | 3 | routi/routi | eef | eef | ok |  |
| t3-05 | original | T3 | single | 3.14 | 1.5 | 2.5 | 2 | 2 | 2 | 2 | 4 | 4.5 | 3 | 5 | 4 | routi/routi | eef | eef | ok |  |
| t3-06 | original | T3 | assertion_reason | 2.79 | 1.5 | 2 | 2 | 2 | 1.5 | 2.5 | 3 | 4 | 3 | 4 | 3 | routi/routi | eef | oof | ok |  |
| t3-07 | original | T3 | numerical | 2.58 | 2.0 | 2 | 2 | 2 | 2.5 | 2 |  | 3.5 | 3 | 4.5 | 3 | routi/routi | eeo | fef | ok | adjudicated: key_correct, minor_fix |
| t3-08 | original | T3 | statements | 3.29 | 2.0 | 3 | 3 | 2.5 | 3 | 3 | 3 | 4 | 3 | 4.5 | 4 | appli/appli | fef | fof | ok |  |
| t3-09 | original | T3 | single | 2.5 | 1.5 | 1.5 | 2 | 2 | 2 | 2 | 3 | 3.5 | 2.5 | 3.5 | 3 | routi/routi | eef | oof | ok |  |
| um01 | original | T3 | single | 3.15 | 2.0 | 2.5 | 2.5 | 2 | 2 | 3 | 3 | 4 | 3 | 4.5 | 4 | appli/appli | eef | eef | ok |  |
| um02 | original | T3 | single | 3.0 | 2.0 | 2 | 2 | 2 | 2.5 | 2.5 | 4 | 4 | 3 | 4.5 | 3.5 | appli/routi | eof | oof | ok |  |
| um03 | original | T3 | single | 3.36 | 2.5 | 3 | 3 | 2.5 | 3 | 3 | 4 | 3.5 | 3 | 5 | 4 | appli/appli | fef | fef | ok |  |
| t4-01 | original | T4 | single | 2.36 | 1.0 | 1 | 1 | 1 | 1 | 1 | 2.5 | 5 | 4 | 5 | 2 | routi/routi | eef | eee | ok |  |
| t4-02 | original | T4 | match_list | 2.5 | 2.0 | 1.5 | 1 | 2 | 2.5 | 1 | 3 | 5 | 3.5 | 5 | 2.5 | routi/routi | fef | eoe | ok |  |
| t4-03 | original | T4 | multi | 2.57 | 2.0 | 2 | 1.5 | 2 | 2 | 1.5 | 3 | 4 | 3 | 4.5 | 3 | routi/routi | eef | eef | ok |  |
| t4-04 | original | T4 | assertion_reason | 2.79 | 2.0 | 2.5 | 2 | 2 | 2 | 2.5 | 2.5 | 4 | 3 | 4 | 3 | routi/routi | fef | ooe | ok |  |
| t4-05 | original | T4 | single | 2.43 | 1.0 | 1.5 | 1 | 1 | 1 | 1.5 | 3 | 5 | 3 | 4 | 2 | routi/routi | eef | eee | ok |  |
| t4-06 | original | T4 | multi | 3.0 | 2.0 | 2 | 2 | 2 | 2.5 | 2 | 3 | 4.5 | 4 | 5 | 3.5 | routi/routi | feo | eee | ok |  |
| um13 | original | T4 | single | 3.0 | 2.0 | 2 | 2 | 2 | 2.5 | 2.5 | 3 | 4 | 4 | 4.5 | 3.5 | routi/routi | fef | eef | ok |  |
| t5-01 | original | T5 | single | 2.5 | 1.0 | 1.5 | 1.5 | 1 | 1.5 | 1 | 3 | 4.5 | 3.5 | 4.5 | 2.5 | routi/routi | eef | eee | ok |  |
| t5-02 | original | T5 | single | 2.5 | 1.5 | 2 | 1.5 | 1.5 | 1.5 | 1 | 2.5 | 5 | 3.5 | 5 | 2 | routi/routi | eef | eef | ok |  |
| t5-03 | original | T5 | numerical | 2.75 | 2.0 | 2 | 2 | 2 | 2.5 | 2 |  | 4.5 | 3 | 4 | 3 | routi/routi | fef | fef | ok |  |
| t5-04 | original | T5 | numerical | 3.5 | 2.5 | 3 | 3 | 2.5 | 3.5 | 3.5 |  | 4.5 | 3.5 | 4 | 3.5 | appli/appli | feo | ffh | ok |  |
| t5-05 | original | T5 | multi | 3.35 | 2.5 | 3 | 2.5 | 2.5 | 3 | 3 | 3.5 | 5 | 3 | 4.5 | 3.5 | appli/appli | feo | ofo | ok |  |
| t5-06 | original | T5 | match_list | 3.0 | 2.0 | 2 | 2 | 2 | 2.5 | 2.5 | 3 | 5 | 3.5 | 4.5 | 3 | routi/routi | fef | feo | ok |  |
| t5-07 | original | T5 | single | 2.93 | 2.0 | 2 | 2 | 2 | 2 | 1.5 | 3.5 | 4.5 | 4 | 4.5 | 3 | routi/routi | fef | eef | ok |  |
| um15 | original | T5 | single | 3.07 | 2.0 | 2.5 | 2 | 2 | 2 | 2 | 3 | 5 | 4 | 5 | 3 | routi/appli | fef | fee | ok |  |
| um16 | original | T5 | single | 3.42 | 2.5 | 3 | 3 | 2.5 | 3 | 2.5 | 3.5 | 4.5 | 4 | 4 | 3.5 | appli/appli | fef | feo | ok |  |
| t6-01 | original | T6 | single | 2.5 | 1.5 | 2 | 1.5 | 1.5 | 1.5 | 1 | 2.5 | 5 | 3.5 | 5 | 2 | routi/routi | eef | eef | ok |  |
| t6-02 | original | T6 | numerical | 2.83 | 2.0 | 2 | 2 | 2 | 2 | 1.5 |  | 5 | 4 | 4.5 | 2.5 | routi/routi | fef | fee | ok |  |
| t6-03 | original | T6 | single | 2.71 | 2.0 | 2 | 2 | 2 | 2 | 2.5 | 2.5 | 4 | 3 | 4 | 3 | appli/routi | eef | eee | ok |  |
| t6-04 | original | T6 | numerical | 3.08 | 2.0 | 2.5 | 2 | 2 | 2 | 3 |  | 5 | 3 | 4.5 | 3 | appli/routi | fef | eeo | ok |  |
| t6-05 | original | T6 | multi | 3.85 | 3.0 | 4 | 3.5 | 3 | 3.5 | 3.5 | 4 | 4.5 | 3 | 4.5 | 4.5 | appli/multi | ofo | ofo | ok |  |
| t6-06 | original | T6 | single | 2.93 | 2.0 | 2 | 2 | 2 | 2 | 2.5 | 3 | 4.5 | 3.5 | 4 | 3 | appli/appli | fef | eef | ok |  |
| t6-07 | original | T6 | assertion_reason | 2.86 | 2.0 | 2 | 2 | 2 | 2 | 2 | 2.5 | 5 | 3.5 | 4.5 | 3 | routi/routi | eef | eof | ok |  |
| t6-08 | original | T6 | statements | 3.38 | 2.5 | 3 | 2.5 | 3 | 2.5 | 3 | 3 | 4.5 | 3.5 | 4.5 | 4 | appli/appli | fef | fef | ok |  |
| t6-09 | original | T6 | numerical | 2.17 | 1.5 | 1.5 | 1.5 | 1.5 | 1.5 | 1.5 |  | 4 | 2.5 | 4 | 2 | routi/routi | fef | eee | ok |  |
| um14 | original | T6 | single | 3.36 | 3.0 | 3 | 2.5 | 3 | 2.5 | 2.5 | 3 | 4.5 | 4.5 | 5 | 3.5 | appli/appli | fef | fef | ok |  |
| um17 | original | T6 | numerical | 2.83 | 2.0 | 2 | 2 | 2 | 2.5 | 2.5 |  | 4.5 | 3 | 4.5 | 3 | routi/appli | feo | eeo | ok |  |
| um18 | original | T6 | multi | 3.15 | 2.0 | 2 | 2 | 2 | 2.5 | 1.5 | 3.5 | 5 | 4 | 5 | 4 | routi/routi | fef | feo | ok |  |
| t7-01 | original | T7 | numerical | 2.75 | 2.0 | 2 | 2 | 2 | 2.5 | 1.5 |  | 4.5 | 3.5 | 5 | 3 | routi/routi | fef | eef | ok |  |
| t7-02 | original | T7 | single | 3.07 | 2.0 | 2 | 2 | 2 | 3 | 3 | 3 | 5 | 3 | 4 | 3.5 | appli/routi | eef | eof | ok |  |
| t7-03 | original | T7 | numerical | 2.92 | 2.0 | 2.5 | 2.5 | 2 | 2.5 | 1.5 |  | 4 | 3.5 | 5 | 3.5 | appli/routi | fef | fee | ok |  |
| t7-04 | original | T7 | single | 3.79 | 2.5 | 3.5 | 3 | 2.5 | 3 | 3 | 4 | 4.5 | 4 | 4.5 | 4.5 | appli/appli | fef | feh | ok | solution: correct_but_incomplete |
| t7-05 | original | T7 | numerical | 2.83 | 1.5 | 2 | 1.5 | 1.5 | 1.5 | 2 |  | 5 | 3.5 | 5 | 3 | routi/routi | eeo | eeo | ok |  |
| t7-06 | original | T7 | multi | 2.36 | 1.5 | 2 | 1.5 | 1.5 | 1.5 | 1 | 2.5 | 4 | 2.5 | 4.5 | 3 | routi/routi | eef | eef | ok |  |
| t7-07 | original | T7 | statements | 3.36 | 2.5 | 3.5 | 3 | 2.5 | 3 | 3.5 | 2.5 | 4 | 3.5 | 4.5 | 3.5 | appli/appli | fef | fof | ok |  |
| t7-08 | original | T7 | assertion_reason | 2.85 | 1.5 | 2 | 2 | 2 | 2 | 2 | 3.5 | 4.5 | 3 | 4 | 3 | routi/routi | oof | eoe | ok |  |
| t7-09 | original | T7 | numerical | 3.5 | 2.5 | 3.5 | 3.5 | 2.5 | 3.5 | 3.5 |  | 3.5 | 3 | 4.5 | 4 | appli/multi | fef | ffh | ok |  |
| um04 | original | T7 | single | 3.43 | 2.5 | 2.5 | 2.5 | 2.5 | 3 | 2 | 4 | 5 | 4 | 5 | 4 | appli/appli | fef | feo | ok |  |
| um05 | original | T7 | single | 3.35 | 2.5 | 3 | 2.5 | 2.5 | 2.5 | 2 | 3.5 | 4.5 | 4 | 5 | 4 | routi/appli | fef | fef | ok | solution: correct_but_incomplete |
| um06 | original | T7 | numerical | 2.83 | 2.0 | 2.5 | 2 | 2 | 2 | 1.5 |  | 4.5 | 3.5 | 5 | 3 | appli/routi | fef | fee | ok |  |
| um07 | original | T7 | single | 2.79 | 1.0 | 2 | 1.5 | 1 | 1.5 | 2 | 3 | 4.5 | 3 | 4 | 3.5 | routi/routi | eef | eef | ok |  |
| um08 | original | T7 | multi | 3.79 | 3.0 | 3.5 | 3.5 | 3 | 3.5 | 3.5 | 4 | 4 | 3 | 4.5 | 5 | appli/multi | feo | ofo | ok |  |
| um20 | original | T7 | single | 3.43 | 2.5 | 3 | 3 | 2 | 2 | 3 | 4 | 4 | 3 | 4 | 4 | appli/appli | oof | eef | ok |  |
| t8-01 | original | T8 | single | 3.79 | 3.5 | 3.5 | 3.5 | 3.5 | 4 | 3.5 | 4 | 3.5 | 4 | 5 | 4.5 | appli/multi | fef | hfh | ok | adjudicated: key_correct, minor_fix; solution: minor_error |
| t8-02 | original | T8 | single | 3.43 | 2.5 | 2.5 | 3.5 | 3 | 3.5 | 2.5 | 4 | 4 | 3.5 | 5 | 4 | appli/appli | fef | ffo | ok | solution: correct_but_incomplete |
| t8-03 | original | T8 | numerical | 3.33 | 2.5 | 2.5 | 3 | 3 | 3.5 | 2.5 |  | 4.5 | 3.5 | 5 | 4 | appli/appli | fef | feo | ok | adjudicated: key_correct, minor_fix |
| t8-04 | original | T8 | numerical | 3.0 | 2.0 | 2.5 | 2 | 2 | 2 | 2.5 |  | 5 | 3 | 5 | 3 | routi/routi | feo | eeo | ok |  |
| t8-05 | original | T8 | single | 2.65 | 2.0 | 2 | 2 | 2 | 2 | 1.5 | 3 | 4.5 | 3 | 5 | 2.5 | routi/routi | fef | eef | ok |  |
| t8-06 | original | T8 | single | 2.14 | 1.0 | 1 | 1 | 1 | 1 | 1 | 2.5 | 4.5 | 3 | 3.5 | 2 | routi/routi | eef | eoe | ok |  |
| t8-07 | original | T8 | multi | 3.21 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 | 3.5 | 4 | 3 | 4.5 | 4.5 | routi/appli | oeo | ofo | ok |  |
| t8-08 | original | T8 | numerical | 2.42 | 1.5 | 1.5 | 2 | 1.5 | 2.5 | 1.5 |  | 3.5 | 3.5 | 4 | 2.5 | routi/routi | eee | eef | ok | solution: minor_error |
| um09 | original | T8 | single | 3.79 | 3.5 | 3.5 | 3.5 | 3.5 | 4.5 | 3 | 4 | 4 | 4 | 5 | 4.5 | appli/multi | fff | hfh | ok | solution: correct_but_incomplete |
| um10 | original | T8 | single | 3.71 | 3.5 | 3.5 | 3.5 | 3.5 | 4 | 3 | 4 | 3.5 | 4 | 5 | 4.5 | appli/multi | fef | hfh | ok | adjudicated: key_correct, minor_fix; solution: correct_but_incomplete |
| um11 | original | T8 | numerical | 3.17 | 2.0 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 |  | 5 | 3 | 4.5 | 3.5 | routi/appli | fef | eef | ok |  |
| um12 | original | T8 | single | 3.43 | 2.5 | 3 | 3 | 3 | 3 | 3 | 3.5 | 4 | 3.5 | 4.5 | 4 | appli/appli | fef | fef | ok |  |
| pyq-jm-2026-0402s1-26 | JEE Main | T5 | single | 2.85 | 2.0 | 2.5 | 2.5 | 2.5 | 2.5 | 2 | 2.5 | 4 | 4 | 4.5 | 2.5 | routi/routi | fef | fee | ok |  |
| pyq-jm-2026-0402s2-26 | JEE Main | T5 | single | 3.08 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 | 3 | 4 | 4 | 4.5 | 3 | appli/appli | fef | feo | ok |  |
| pyq-jm-2026-0404s2-26 | JEE Main | T5 | match_list | 2.71 | 1.5 | 1.5 | 1.5 | 1.5 | 2 | 1 | 3 | 5 | 4.5 | 4.5 | 2.5 | routi/routi | fef | fee | ok |  |
| pyq-jm-2026-0405s1-27 | JEE Main | T5 | single | 3.08 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 | 2 | 3 | 5 | 4 | 4.5 | 2.5 | appli/appli | fef | fee | ok |  |
| pyq-jm-2026-0406s1-27 | JEE Main | T5 | single | 3.35 | 2.5 | 3 | 3 | 3 | 3 | 2.5 | 3 | 4 | 4.5 | 5 | 3.5 | appli/appli | fef | feh | ok |  |
| pyq-jm-2026-0406s2-27 | JEE Main | T5 | single | 2.57 | 1.5 | 1.5 | 1.5 | 2 | 2 | 1 | 2.5 | 4.5 | 4.5 | 4.5 | 2.5 | routi/routi | fef | fee | ok |  |
| pyq-jm-2026-0405s2-26 | JEE Main | T6 | single | 3.21 | 3.0 | 3 | 3 | 3 | 3 | 3 | 2.5 | 3.5 | 4.5 | 4 | 3 | appli/appli | feo | feo | ok |  |
| pyq-jm-2026-0408s2-26 | JEE Main | T6 | single | 2.5 | 1.5 | 1.5 | 2 | 1.5 | 1.5 | 2.5 | 2.5 | 3 | 3.5 | 3 | 2.5 | routi/routi | eee | fef | ok | adjudicated: key_correct, minor_fix |
| pyq-jm-2026-0408s2-27 | JEE Main | T6 | single | 3.5 | 3.0 | 3 | 3 | 3 | 3.5 | 3 | 3 | 4.5 | 4.5 | 4.5 | 3.5 | appli/appli | feh | feo | ok |  |
| pyq-jm-2026-0402s1-27 | JEE Main | T7 | single | 3.0 | 3.0 | 3 | 2.5 | 3 | 3.5 | 2 | 3 | 3.5 | 4 | 5 | 3 | appli/appli | fef | ffo | ok |  |
| pyq-jm-2026-0405s2-27 | JEE Main | T7 | single | 2.92 | 2.0 | 2.5 | 2 | 2 | 2 | 2 | 3 | 3 | 4.5 | 5 | 3.5 | routi/routi | fef | fee | ok |  |
| pyq-jm-2026-0406s1-26 | JEE Main | T7 | single | 3.08 | 2.5 | 2 | 2.5 | 2.5 | 2.5 | 2 | 3 | 4 | 4.5 | 5 | 3.5 | routi/appli | fef | fef | ok |  |
| pyq-jm-2026-0406s2-26 | JEE Main | T7 | single | 2.42 | 1.0 | 1.5 | 1 | 1 | 1.5 | 1 | 2.5 | 4.5 | 4.5 | 5 | 2 | routi/routi | eef | eef | ok |  |
| pyq-jm-2026-0402s2-32 | JEE Main | T8 | single | 3.21 | 3.0 | 2.5 | 3 | 3 | 3 | 2 | 3 | 4 | 4.5 | 5 | 3.5 | appli/appli | fef | fef | ok |  |
| pyq-jm-2026-0404s1-26 | JEE Main | T8 | single | 2.85 | 1.5 | 2 | 2 | 2 | 2 | 1.5 | 3 | 4.5 | 4 | 5 | 3 | routi/routi | fef | eef | ok |  |
| pyq-jm-2026-0405s1-26 | JEE Main | T8 | single | 3.0 | 2.0 | 2 | 2 | 2 | 2 | 2 | 3 | 4.5 | 4.5 | 4.5 | 3 | routi/routi | fef | fef | ok |  |
| pyq-ja-2025-1-06 | JEE Advanced | T3 | multi | 3.21 | 3.0 | 2.5 | 2.5 | 3 | 2.5 | 3 | 3.5 | 3 | 4.5 | 5 | 3.5 | appli/appli | fff | ffo | ok |  |
| pyq-ja-2015-2-10 | JEE Advanced | T5 | multi | 3.85 | 4.0 | 3.5 | 3 | 4 | 3.5 | 3.5 | 3 | 5 | 5 | 4 | 4 | multi/multi | hfh | hfh | ok |  |
| pyq-ja-2018-1-15 | JEE Advanced | T5 | single | 3.14 | 2.0 | 3 | 2 | 2 | 2 | 2 | 3 | 4.5 | 4.5 | 4.5 | 3 | routi/appli | feo | fef | ok |  |
| pyq-ja-2018-1-16 | JEE Advanced | T5 | single | 2.93 | 2.0 | 2 | 2 | 2 | 2 | 1.5 | 3 | 5 | 4 | 4.5 | 3 | appli/routi | fef | efe | ok |  |
| pyq-ja-2019-1-11 | JEE Advanced | T5 | multi | 4.29 | 4.0 | 4 | 4 | 4 | 4 | 4 | 4 | 5 | 5 | 4.5 | 4 | chall/chall | hfo | hfh | ok |  |
| pyq-ja-2020-1-09 | JEE Advanced | T5 | multi | 4.07 | 4.0 | 4 | 4 | 4 | 4 | 4 | 3 | 5 | 4.5 | 4 | 4 | chall/chall | hfo | hfo | ok |  |
| pyq-ja-2021-2-04 | JEE Advanced | T5 | multi | 3.85 | 3.5 | 3.5 | 3 | 3 | 3.5 | 3.5 | 3.5 | 4.5 | 5 | 4 | 4 | multi/multi | ffo | hfh | ok |  |
| pyq-ja-2022-2-04 | JEE Advanced | T5 | numerical | 3.58 | 3.0 | 3 | 3 | 3.5 | 4 | 3 |  | 4.5 | 5 | 4 | 3 | appli/multi | ffo | feo | ok |  |
| pyq-ja-2025-2-01 | JEE Advanced | T5 | single | 4.0 | 4.0 | 4 | 3.5 | 4 | 4 | 4.5 | 3 | 4.5 | 4.5 | 4.5 | 4 | multi/multi | hfh | hfh | ok |  |
| pyq-ja-2010-1-71 | JEE Advanced | T6 | single | 3.5 | 3.0 | 3 | 3 | 3 | 3 | 3.5 | 3 | 4.5 | 4 | 3 | 3.5 | appli/appli | ffo | feo | ok |  |
| pyq-ja-2011-1-38 | JEE Advanced | T6 | single | 3.43 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 | 3 | 3.5 | 5 | 4 | 4.5 | 3.5 | appli/appli | fef | fef | ok |  |
| pyq-ja-2011-1-39 | JEE Advanced | T6 | single | 3.29 | 3.0 | 3 | 3 | 3 | 3 | 3.5 | 3 | 4 | 3.5 | 3 | 3 | appli/multi | ofo | hfh | ok |  |
| pyq-ja-2014-1-15 | JEE Advanced | T6 | numerical | 3.58 | 3.0 | 3 | 3.5 | 3.5 | 3 | 3.5 |  | 4 | 4.5 | 4.5 | 3 | appli/appli | fff | feo | ok |  |
| pyq-ja-2015-1-10 | JEE Advanced | T6 | multi | 3.71 | 3.0 | 3.5 | 3 | 3 | 3 | 3 | 3 | 5 | 5 | 4.5 | 3.5 | appli/appli | ffh | ffo | ok |  |
| pyq-ja-2016-1-10 | JEE Advanced | T6 | multi | 4.08 | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 | 4 | 5 | 5 | 4.5 | 4 | appli/multi | ffh | hfh | ok |  |
| pyq-ja-2024-1-01 | JEE Advanced | T6 | single | 3.43 | 3.0 | 3 | 3 | 3 | 2.5 | 2.5 | 3 | 4.5 | 5 | 4.5 | 3 | appli/appli | ffh | feo | ok |  |
| pyq-ja-2026-2-14 | JEE Advanced | T6 | numerical | 3.58 | 3.0 | 3.5 | 3 | 3 | 3.5 | 3 |  | 4 | 4.5 | 4.5 | 3.5 | multi/appli | ffh | feh | ok |  |
| pyq-ja-2008-1-24 | JEE Advanced | T7 | single | 3.57 | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 | 3 | 3 | 4 | 4 | 4.5 | 4 | appli/multi | fff | hfo | ok |  |
| pyq-ja-2009-1-50 | JEE Advanced | T7 | multi | 3.92 | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 | 4 | 4 | 4 | 4.5 | 3.5 | 4 | appli/multi | ffo | hfh | ok |  |
| pyq-ja-2010-1-66 | JEE Advanced | T7 | multi | 3.43 | 3.0 | 3 | 3 | 3 | 3 | 2.5 | 3.5 | 3.5 | 4.5 | 5 | 4 | appli/appli | fff | ffh | ok |  |
| pyq-ja-2012-1-04 | JEE Advanced | T7 | single | 3.79 | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 | 3 | 4 | 4.5 | 4 | 5 | 4 | appli/multi | fff | hfo | ok |  |
| pyq-ja-2013-2-01 | JEE Advanced | T7 | multi | 3.71 | 3.5 | 4 | 3.5 | 3.5 | 3 | 3.5 | 3.5 | 3.5 | 4 | 4 | 4 | appli/multi | ffo | hfh | ok |  |
| pyq-ja-2014-1-12 | JEE Advanced | T7 | numerical | 3.33 | 3.0 | 3.5 | 3 | 3.5 | 3.5 | 3 |  | 3 | 4 | 4.5 | 3.5 | multi/multi | hfo | feo | A ok, B x | adjudicated: depends_on_convention, minor_fix |
| pyq-ja-2015-2-02 | JEE Advanced | T7 | numerical | 3.5 | 3.0 | 3 | 3 | 3 | 3 | 2.5 |  | 4.5 | 4.5 | 4.5 | 3.5 | appli/appli | ffh | feo | ok |  |
| pyq-ja-2016-2-09 | JEE Advanced | T7 | multi | 3.42 | 3.5 | 3 | 3 | 4 | 4 | 2.5 | 3.5 | 3.5 | 4.5 | 5 | 4 | multi/multi | ffh | hfh | ok |  |
| pyq-ja-2017-2-07 | JEE Advanced | T7 | single | 4.07 | 4.0 | 4 | 4 | 4 | 4 | 4 | 3 | 4.5 | 5 | 4.5 | 4 | chall/chall | hfh | hfo | ok |  |
| pyq-ja-2018-1-17 | JEE Advanced | T7 | single | 3.43 | 3.0 | 3 | 3 | 3 | 2.5 | 3 | 3 | 4.5 | 4.5 | 4 | 3 | appli/appli | ffh | hfo | ok |  |
| pyq-ja-2018-1-18 | JEE Advanced | T7 | single | 3.79 | 3.5 | 3.5 | 3.5 | 3.5 | 3 | 3.5 | 3.5 | 4.5 | 4.5 | 3.5 | 3.5 | multi/appli | hfo | hfo | ok |  |
| pyq-ja-2020-2-15 | JEE Advanced | T7 | numerical | 3.67 | 3.5 | 3.5 | 3 | 3.5 | 4 | 2.5 |  | 4 | 5 | 4.5 | 4 | multi/multi | ffh | feo | ok |  |
| pyq-ja-2023-1-10 | JEE Advanced | T7 | numerical | 3.67 | 3.0 | 3.5 | 3 | 3 | 3 | 2.5 |  | 4.5 | 5 | 4.5 | 3.5 | appli/appli | ffo | ffo | A ok, B x |  |
| pyq-ja-2024-2-08 | JEE Advanced | T7 | numerical | 3.25 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 |  | 4 | 4.5 | 5 | 3.5 | routi/appli | feo | feo | ok |  |
| pyq-ja-2025-1-12 | JEE Advanced | T7 | numerical | 3.75 | 3.0 | 3 | 3 | 3.5 | 3.5 | 3.5 |  | 4 | 5 | 4.5 | 4 | appli/appli | ffo | ffo | A ok, B x |  |
| pyq-ja-2026-2-11 | JEE Advanced | T7 | numerical | 3.42 | 3.5 | 3.5 | 3 | 3.5 | 3 | 3.5 |  | 3 | 4 | 4 | 3.5 | multi/multi | ffh | feo | ok |  |
| pyq-ja-2010-2-39 | JEE Advanced | T8 | single | 2.65 | 1.0 | 1.5 | 1 | 1 | 1.5 | 1 | 3.5 | 5 | 4 | 5 | 2.5 | routi/routi | eef | eef | ok |  |
| pyq-ja-2011-2-27 | JEE Advanced | T8 | single | 3.5 | 3.0 | 2.5 | 3 | 3 | 3 | 2 | 3 | 5 | 5 | 5 | 4 | multi/multi | fef | fee | ok |  |
| pyq-ja-2013-1-01 | JEE Advanced | T8 | single | 3.35 | 3.0 | 3 | 3 | 3 | 3 | 2.5 | 3.5 | 4 | 4 | 5 | 3.5 | appli/appli | fff | fef | ok |  |
| pyq-ja-2015-1-09 | JEE Advanced | T8 | multi | 3.85 | 4.0 | 4 | 4 | 4 | 4 | 3.5 | 3.5 | 4 | 4 | 5 | 4 | chall/multi | hfh | hfo | ok |  |
| pyq-ja-2016-2-06 | JEE Advanced | T8 | single | 4.08 | 3.5 | 3.5 | 3.5 | 3.5 | 4 | 3.5 | 4 | 4.5 | 5 | 5 | 4.5 | chall/appli | ffh | hfo | ok |  |
| pyq-ja-2018-2-11 | JEE Advanced | T8 | numerical | 4.0 | 3.5 | 3.5 | 3.5 | 3.5 | 3.5 | 4 |  | 4.5 | 5 | 3 | 3.5 | multi/chall | fff | hfo | ok |  |
| pyq-ja-2021-1-01 | JEE Advanced | T8 | single | 3.5 | 3.0 | 3 | 3 | 3 | 3.5 | 3 | 3.5 | 3 | 5 | 5 | 4 | appli/appli | fff | ffh | A ok, B x |  |
| pyq-ja-2022-2-17 | JEE Advanced | T8 | single | 3.65 | 4.0 | 3.5 | 3.5 | 3.5 | 4 | 3.5 | 3.5 | 3 | 4.5 | 5 | 4 | multi/chall | hfo | hfo | ok |  |
| pyq-ja-2025-1-04 | JEE Advanced | T8 | single | 3.21 | 3.0 | 3 | 3 | 3 | 3.5 | 3.5 | 3 | 2.5 | 4 | 5 | 3.5 | appli/appli | fef | feh | A x, B x |  |
| pyq-ja-2026-2-10 | JEE Advanced | T8 | numerical | 3.67 | 3.5 | 3 | 3.5 | 3.5 | 3.5 | 3 |  | 4.5 | 4 | 5 | 4 | appli/multi | fff | hfo | ok |  |
| pyq-neet-2020-E1-176 | NEET | T3 | single | 2.85 | 1.5 | 2 | 1.5 | 1.5 | 1.5 | 1.5 | 3 | 4.5 | 4.5 | 5 | 3 | routi/routi | eef | fef | ok |  |
| pyq-neet-2022-R6-047 | NEET | T3 | single | 2.71 | 2.0 | 2 | 2 | 2 | 2 | 1 | 3 | 4 | 4 | 5 | 3 | routi/routi | fef | eef | ok |  |
| pyq-neet-2026-11-014 | NEET | T3 | single | 3.0 | 2.0 | 2 | 2 | 2 | 2.5 | 2 | 3 | 4 | 4.5 | 5 | 3.5 | routi/routi | fef | fef | A x, B x | adjudicated: key_wrong, sound |
| pyq-neet-2018-AA-033 | NEET | T4 | single | 2.0 | 1.0 | 1 | 1 | 1 | 1 | 1 | 2.5 | 4 | 3 | 1.5 | 1.5 | routi/routi | eef | eef | ok |  |
| pyq-neet-2022-R6-028 | NEET | T4 | single | 2.29 | 1.0 | 1 | 1 | 1 | 1 | 1 | 3 | 4 | 4 | 3.5 | 2 | routi/routi | eef | eee | ok |  |
| pyq-neet-2024-S6-023 | NEET | T4 | single | 2.43 | 1.0 | 1 | 1 | 1 | 1 | 1.5 | 3 | 4.5 | 4 | 4 | 2 | routi/routi | eef | eee | ok |  |
| pyq-neet-2019-P1-020 | NEET | T5 | single | 2.36 | 1.0 | 1 | 1 | 1 | 1 | 1 | 3 | 4.5 | 4 | 3 | 2 | routi/routi | eef | eee | ok |  |
| pyq-neet-2020-E1-167 | NEET | T5 | single | 2.43 | 1.0 | 1 | 1 | 1 | 1 | 1 | 3 | 5 | 4 | 4.5 | 2 | routi/routi | eef | eee | ok |  |
| pyq-neet-2021-M4-032 | NEET | T5 | single | 2.85 | 2.0 | 2 | 1.5 | 2 | 2.5 | 2 | 3 | 5 | 4 | 4.5 | 2.5 | routi/routi | eef | eef | ok |  |
| pyq-neet-2022-R6-024 | NEET | T5 | single | 2.79 | 2.0 | 2 | 2 | 2 | 2 | 1 | 3 | 4.5 | 4 | 4.5 | 3 | routi/routi | fef | eef | ok |  |
| pyq-neet-2022-R6-039 | NEET | T5 | single | 2.85 | 2.0 | 2 | 1.5 | 2 | 2.5 | 1 | 3 | 5 | 4.5 | 4.5 | 3 | routi/routi | fef | fee | ok |  |
| pyq-neet-2020-E1-159 | NEET | T6 | single | 2.43 | 1.0 | 1 | 1 | 1 | 1 | 1.5 | 3 | 4.5 | 4 | 3.5 | 2 | routi/routi | eef | eef | ok |  |
| pyq-neet-2021-M4-009 | NEET | T6 | single | 3.21 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 | 2.5 | 3 | 5 | 4 | 4.5 | 3 | routi/appli | fef | fef | ok |  |
| pyq-neet-2024-S6-050 | NEET | T6 | single | 3.0 | 2.0 | 2 | 2 | 2 | 2 | 2 | 3 | 4.5 | 4.5 | 4.5 | 3 | routi/routi | fef | eef | ok |  |
| pyq-neet-2025-45-024 | NEET | T6 | single | 4.14 | 4.0 | 4 | 4 | 4 | 4 | 4 | 4 | 4 | 5 | 4 | 4 | chall/chall | hfh | hfh | ok |  |
| pyq-neet-2026-11-001 | NEET | T6 | single | 2.36 | 2.0 | 2 | 2 | 2 | 2 | 2.5 | 2 | 3 | 3 | 3 | 2 | routi/routi | eef | eef | ok |  |
| pyq-neet-2019-P1-044 | NEET | T7 | single | 3.0 | 2.0 | 2.5 | 2 | 2 | 2 | 2 | 2.5 | 4 | 4.5 | 5 | 3.5 | routi/routi | fef | fee | ok |  |
| pyq-neet-2023-G6-007 | NEET | T7 | single | 3.0 | 2.0 | 2 | 2 | 2 | 2.5 | 1.5 | 3.5 | 4.5 | 4.5 | 5 | 3 | routi/routi | fef | fee | ok |  |
| pyq-neet-2023-G6-023 | NEET | T7 | single | 2.21 | 1.0 | 1 | 1 | 1 | 1 | 1 | 2.5 | 4 | 4 | 4 | 2 | routi/routi | eef | eoe | ok |  |
| pyq-neet-2025-45-042 | NEET | T7 | single | 2.71 | 1.5 | 2 | 1.5 | 1.5 | 1.5 | 1 | 3 | 4 | 4.5 | 5 | 3 | routi/routi | eef | eef | ok |  |
| pyq-neet-2018-AA-037 | NEET | T8 | single | 2.92 | 2.5 | 2.5 | 2.5 | 2.5 | 3 | 2 | 3 | 3 | 4 | 5 | 3.5 | appli/appli | fef | fef | ok |  |
| pyq-neet-2019-F1-023 | NEET | T8 | single | 2.79 | 2.0 | 2 | 2 | 2 | 2 | 1 | 3 | 5 | 4 | 5 | 2.5 | routi/routi | fef | eee | ok |  |
| pyq-neet-2020-E1-146 | NEET | T8 | single | 2.36 | 1.0 | 1.5 | 1 | 1 | 1 | 1 | 2 | 5 | 4 | 4.5 | 2 | routi/routi | eef | eee | ok |  |
| pyq-neet-2021-M4-022 | NEET | T8 | single | 2.57 | 1.0 | 1.5 | 1 | 1 | 1.5 | 1 | 3 | 5 | 4 | 5 | 2.5 | routi/routi | eef | eee | ok |  |
| pyq-neet-2024-S6-012 | NEET | T8 | single | 2.93 | 2.0 | 2 | 2 | 2 | 2 | 2 | 3 | 4.5 | 4 | 4.5 | 3 | routi/routi | fef | fef | ok |  |
| pyq-neet-2025-45-025 | NEET | T8 | single | 3.21 | 2.5 | 2.5 | 2.5 | 2.5 | 3 | 2 | 4 | 3 | 4.5 | 5 | 4 | routi/appli | fef | fef | ok |  |
| pyq-neet-2026-11-025 | NEET | T8 | single | 3.0 | 1.5 | 2 | 1.5 | 1.5 | 2 | 1 | 4 | 5 | 4.5 | 5 | 3 | routi/routi | eef | eef | ok |  |
