# Benchmark: 80 generated Units and Measurement questions vs 86 JEE Main, JEE Advanced and NEET PYQs

2026-10-16. Evaluation only: no question, dataset, database or app was changed.

## Verdict

**The pipeline produces correct, clean, NEET-to-JEE-Main-level questions consistently. It does not produce JEE
Advanced-standard questions, and it is not yet consistently exam-standard for JEE Main.**

- **Correctness is the strength.** All 80 keys were reproduced by both blind reviewers and by a separate
  solution check (80/80). No original has a wrong key or two defensible answers. The PYQ set, by contrast,
  surfaced one wrong (provisional) key and one convention-dependent official answer.
- **Depth is the weakness.** Our questions average estimated difficulty 1.93 (1-5 scale), against JEE Main 2.19,
  NEET 1.74 and JEE Advanced 3.20. 74 of 80 sit at difficulty 1-2. Reviewers judged only 12 of 160 ratings to "fit"
  JEE Advanced.
- **They are recognisably generated.** Blind reviewers identified the origin of every question they committed on
  (reviewer A: 160/160). The tells were consistent: tidy invented numbers, stated conventions and hints, generic
  framing, uniform figure style. Exam authenticity is the largest gap (3.26 vs 4.13-4.50 for the PYQs).
- **Quality varies by how a batch was made.** The first 20 questions (written per skill) score clearly higher
  (quality 3.25, difficulty 2.35) than the 60 written to topic quotas (2.79, 1.78), and the 12 quota items for the
  introductory topics, which the exams do not test directly, are the weakest in the set (2.37, 1.17).

| Exam | Readiness of the originals | Evidence |
|---|---|---|
| **NEET** | **Mostly ready**, after small fixes | Quality 2.91 vs NEET 2.76; difficulty 1.93 vs 1.74; 100 of 160 ratings "fit NEET"; 44 of 80 meet the NEET median for their topic. Gaps: authenticity (3.26 vs 4.13), 28 items too easy (difficulty ≤ 1.5). |
| **JEE Main** | **Partly ready** | Quality 2.91 vs 2.96 (level), difficulty 1.93 vs 2.19 (lower); 65 of 160 ratings "fit", 79 "too easy"; 22 of 80 meet the JEE Main median for their topic. |
| **JEE Advanced** | **Not ready** | Lower on every depth criterion (conceptual depth 2.23 vs 3.22, reasoning 2.09 vs 3.10, novelty 2.11 vs 3.09) and difficulty (1.93 vs 3.20) in every topic and type cell; 4 of 80 meet the JEE Advanced median. The multi-correct and numerical formats are JEE Advanced's, but the content inside them is NEET-level (difficulty 1.8-2.1). |

## What was done

1. **Rubric** (`RUBRIC.md`): ten criteria scored 1-5 with written anchors for every level (conceptual depth,
   reasoning, difficulty, meaningful solving steps, novelty, distractors, correctness, exam authenticity,
   relevance, diagnostic value), plus estimated difficulty, target-exam fit, category, required concepts and
   steps, issues, the reviewer's own answer, confidence and an origin guess. The rubric says outright that more
   steps does not mean harder or better.
2. **Blind pool**: the 166 questions were shuffled under neutral IDs, with source labels removed, options
   relabelled A-D, decimals and line breaks normalised, and figures renamed. Keys and explanations were withheld.
3. **Two independent reviewers**: reviewer A (Claude Opus) and reviewer B (Claude Sonnet), each in 6 batches,
   with a different random order per reviewer so batches do not line up. Each solved every question before
   scoring it.
4. **Answer verification by code**: each reviewer's answer was compared with the key (`analyze.py`), with
   numerical ranges where the official key gives them.
5. **Adjudication** (Claude Opus, not blind): the 24 questions where a reviewer disagreed with the key, the
   reviewers' quality scores diverged by 1 point or more, or a reviewer flagged an original as ambiguous or wrong.
   The adjudicator measured figure tick positions in pixels and recorded disagreements instead of resolving them.
6. **Solution check** (Claude Opus): every written solution of the 80 originals, step by step.

### Limits (read before using the numbers)

- **All scores are model judgements, not measured student difficulty.** No student data was used.
- **Blinding failed** (table below). Reviewers knew, in effect, which questions were generated, so scores that
  depend on impressions (authenticity above all, novelty to a degree) may carry bias against the originals. The
  depth and difficulty gaps are better supported: they rest on concrete evidence in the justifications (what the
  student must infer), they appear within every topic and type, and they agree with the solution-step counts.
- **Both reviewers are Claude models** (different sizes). A non-Claude reviewer or human teachers would make the
  benchmark more independent.
- **Possible recall**: reviewer B said that on two figure questions it partly relied on recall of standard
  answers. Past exam questions may be in the models' training data; this affects the PYQ answer checks, not the
  originals.
- **Reviewer B's evidence text is thin** for the later items of several batches (its own report); its scores are
  used, but its justifications are weaker evidence than reviewer A's.
- **Small cells**: some topic/type comparisons have 1-3 questions; those are indicative only.

## Results

### Aggregate scores (mean of the two reviewers; full tables in `TABLES.md`)

| Criterion | Originals (80) | JEE Main (16) | JEE Advanced (43) | NEET (27) |
|---|---|---|---|---|
| Conceptual depth | 2.23 | 2.28 | **3.22** | 1.85 |
| Reasoning | 2.09 | 2.28 | **3.10** | 1.70 |
| Difficulty (C3) | 2.01 | 2.31 | **3.23** | 1.74 |
| Meaningful steps | 2.23 | 2.44 | **3.24** | 1.89 |
| Novelty | 2.11 | 2.00 | **3.09** | 1.56 |
| Distractors | **3.19** | 2.84 | 3.35 | 3.00 |
| Correctness | **4.38** | 4.09 | 4.20 | 4.33 |
| Exam authenticity | 3.26 | 4.28 | **4.50** | 4.13 |
| Relevance | 4.38 | 4.59 | 4.43 | 4.35 |
| Diagnostic value | 3.19 | 2.94 | **3.65** | 2.72 |
| **Quality composite** | 2.91 | 2.96 | **3.60** | 2.76 |
| Estimated difficulty | 1.93 | 2.19 | **3.20** | 1.74 |

Quality composite = mean of depth, reasoning, novelty, distractors, correctness, authenticity, diagnostic value.

**Where the originals are as good or better**: correctness (4.38, highest of all groups), distractor quality
(3.19, above JEE Main and NEET), diagnostic value (above JEE Main and NEET). Their wrong options are usually built
from named mistakes (a sign error in the zero correction, forgetting the power in error propagation), which the
reviewers recognised.

**Where they fall short**: authenticity everywhere; depth, reasoning, novelty and difficulty against JEE
Advanced; difficulty against JEE Main.

### Difficulty and category

| Estimated difficulty | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Originals | 15 | 59 | 3 | 3 | 0 |
| JEE Main | 1 | 11 | 4 | 0 | 0 |
| JEE Advanced | 1 | 4 | 18 | 20 | 0 |
| NEET | 9 | 17 | 0 | 1 | 0 |

| Category (both reviewers) | routine | application | multiconceptual | challenging |
|---|---|---|---|---|
| Originals (160 ratings) | 104 | 50 | 6 | 0 |
| JEE Main (32) | 17 | 15 | 0 | 0 |
| JEE Advanced (86) | 5 | 42 | 29 | 10 |
| NEET (54) | 48 | 4 | 0 | 2 |

No original was rated "challenging", and only 6 ratings were "multiconceptual". The JEE Advanced questions get
their depth from combining measurement with physics from other chapters (lens, single slit, capacitors,
radioactivity), from non-standard instruments, and from error propagation through functions (sin θ, exponential
decay). The originals do not do this.

### Controlled comparison (same topic, same broad type; quality / difficulty)

| Topic / type | Originals | JEE Main | JEE Advanced | NEET |
|---|---|---|---|---|
| T3 sig. figures / single | 9: 2.96 / 1.78 | - | - | 3: 2.85 / 1.83 |
| T5 dim. formulae / single | 6: 2.90 / 1.83 | 6: 2.94 / 2.08 | 3: 3.36 / 2.67 | 5: 2.66 / 1.60 |
| T6 dim. analysis / single | 6: 2.96 / 2.17 | 3: 3.07 / 2.50 | 4: 3.41 / 2.88 | 5: 3.03 / 2.30 |
| T6 / numerical | 4: 2.73 / 1.88 | - | 2: 3.58 / 3.00 | - |
| T7 errors / single | 8: 3.26 / 2.12 | 4: 2.85 / 2.12 | 5: 3.73 / 3.50 | 4: 2.73 / 1.62 |
| T7 / numerical | 5: 2.97 / 2.00 | - | 7: 3.51 / 3.07 | - |
| T7 / multi | 2: 3.08 / 2.25 | - | 4: 3.62 / 3.38 | - |
| T8 instruments / single | 7: 3.28 / 2.64 | 3: 3.02 / 2.17 | 7: 3.42 / 2.93 | 7: 2.83 / 1.79 |
| T8 / numerical | 4: 2.98 / 2.00 | - | 2: 3.83 / 3.50 | - |

The pattern holds in every cell: originals ≥ NEET, ≈ JEE Main, < JEE Advanced. The best originals are the
error-analysis (T7) and instrument (T8) single-answer items, which match or beat JEE Main in quality.

### Topic-level strengths and weaknesses

| Topic | Originals: n, quality, difficulty | PYQs: n, quality, difficulty | Reading |
|---|---|---|---|
| T1 Introduction | 5, 2.42, 1.10 | none | Exams do not test it directly; the items are recall. |
| T2 SI units | 7, 2.34, 1.21 | none | Same: unit-pair and prefix recall. |
| T3 Significant figures | 12, 2.89, 1.83 | 4, 2.94, 2.12 | On par. |
| T4 Dimensions | 7, 2.66, 1.71 | 3, 2.24, 1.00 | Originals better (the PYQs here are NEET one-liners). |
| T5 Dimensional formulae | 9, 3.00, 2.00 | 19, 3.19, 2.47 | Gap: no EM or fundamental-constant combinations (ε0, μ0, h, e, G, Planck units). |
| T6 Dimensional analysis | 12, 2.97, 2.12 | 16, 3.31, 2.69 | Gap: no "express in terms of chosen constants" or system-of-one-quantity items. |
| T7 Errors | 15, 3.14, 2.10 | 24, 3.34, 2.81 | Best-performing topic, but no error through a function or inside another chapter's experiment. |
| T8 Instruments | 12, 3.17, 2.42 | 20, 3.21, 2.52 | Closest to PYQ level; figures help. Gap: non-standard verniers (VSD > MSD, N+1 = N). |

### Originals that meet or exceed comparable PYQ standards

The criterion: quality and difficulty both at or above the median of that exam's PYQs in the same topic.

- **JEE Advanced**: 4 of 80. t6-05 (pendulum with amplitude: what dimensional analysis can and cannot give),
  um09 and t8-01 (vernier with zero error read from a figure), um10 (screw gauge with negative zero error).
- **JEE Main**: 22 of 80, including t5-04, t5-05, t6-05, t7-04, t7-07, t7-09, t8-01 to t8-04, t8-07, um03, um04,
  um05, um08 to um12, um14, um16, um20.
- **NEET**: 44 of 80 (list in `TABLES.md`).

The strongest originals by quality composite: t6-05 (3.85), um09, t8-01, um08, t7-04 (3.79), um10 (3.71). For
comparison, the strongest PYQs score 4.07-4.29 (JEE Advanced 2019 P1 Q.11, NEET 2025 Q.24, JEE Advanced 2016 P2
Q.6, 2016 P1 Q.10, 2020 P1 Q.9, 2017 P2 Q.7).

### Too easy, repetitive, or poorly designed

- **Too easy** (estimated difficulty ≤ 1.5): 28 of 80. t1-01 to t1-05, t2-01, t2-02, t2-03, t2-05, t2-06, t2-07,
  t3-03 to t3-06, t3-09, t4-01, t4-05, t5-01, t5-02, t6-01, t6-09, t7-05, t7-06, t7-08, t8-06, t8-08, um07.
  Some are fine as NEET warm-ups; as an exam bank they are too many.
- **Lowest quality** (composite < 2.5): t2-07, t1-02, t2-05, t2-06, t8-06, t6-09, t1-04, t2-02, t1-01, t2-01,
  t4-01, t7-06, t2-03, t8-08, t4-05. Eleven of the fifteen come from the T1/T2 quota.
- **Repetitive** (same skill tested the same way; from the reviewers' concept lists, checked by hand):
  - accuracy vs precision, systematic vs random error: um07, um08, um20, t7-02, t7-06, t7-08, t8-07 (seven items);
  - converting a value between unit systems: um17, t1-02, t1-05, t2-05, t6-04, t6-09 (six);
  - reading a vernier or screw gauge with a zero error: um09, um10, t8-01, t8-02, t8-03 (five; these are good
    items, but five is more than this skill needs);
  - least count and vernier design: um11, t8-04, t8-05;
  - limits of dimensional analysis: um18, t6-05, t6-07;
  - deriving exponents: um14, t6-02.
- **Defects found** (adjudicated or solution check):
  - t8-01: figure caption says "ball", stem says "rod".
  - t8-03: "(not 47)" gives the trap away. This was added by me after an earlier reviewer comment.
  - t8-08: "2.60 cm" from a millimetre scale overstates precision. Also my earlier change, made on a reviewer's
    advice; the two reviews contradict each other, recorded below.
  - um10: the stem should say that the linear-scale zero is hidden.
  - t3-07: a numerical box cannot test significant figures (1.54 vs 1.540); make it an MCQ.
  - Solutions that do not explain the traps: um05, um09, um10, t7-04, t8-02, um19.
  - um19 (parallax) is out of the current syllabus, as already marked.

## Validation

**Answers (independently verified)**
- **Originals**: both reviewers' blind answers matched the key on all 80. The solution check reproduced all 80
  keys and read all seven figures by pixel position: 72 solutions correct, 6 correct but incomplete (traps not
  explained), 2 with minor errors (t8-01 caption, t8-08 precision). 0 wrong keys, 0 flawed questions.
- **PYQs**: 6 questions where a reviewer's answer disagreed with the key, all adjudicated:

| PYQ | Key | Reviewers | Adjudication |
|---|---|---|---|
| NEET 2026 (code 11) Q.14 | B, provisional NTA key | both D | **Key wrong**: the answer is 7.7 (D). Confirms the earlier finding. |
| JEE Adv. 2014 P1 Q.12 | 4 (official) | A 4, B 8 | **Recorded disagreement**: 4 under the one-least-count convention; 8 is defensible with strict propagation over two readings. |
| JEE Adv. 2021 P1 Q.1 | C (ours) | A C, B A | Key correct; B applied the zero error with the wrong sign. |
| JEE Adv. 2025 P1 Q.12 | 75-79 (official) | A 75.6, B 10.8 | Key correct; B's error. |
| JEE Adv. 2025 P1 Q.4 | C (official) | both wrong | Key correct (measured); **the cropped figure is too small to read reliably**: re-render it if used. |
| JEE Adv. 2023 P1 Q.10 | 1 (ours) | A 1, B 3 | Key correct; 3 is the question's intended trap. |

**Disagreements kept on record** (not resolved)
- JEE Adv. 2014 P1 Q.12: 4 vs 8, depending on convention.
- t8-08: one reviewer asked for "2.60 cm" (to support a three-figure answer), and the solution check says a
  millimetre scale supports only "2.6 cm". Both are partly right; the item needs a redesign, not a patch.
- t3-01 ("30400 mm") and t3-02 ("4700"): reviewers flagged the trailing-zero convention; the adjudicator ruled
  that the keys hold either way. Recorded as a convention to state.

**Inter-reviewer agreement**: mean absolute difference 0.33-0.54 points per criterion; weighted kappa 0.72-0.79
for depth, reasoning, difficulty, steps and novelty (substantial), but 0.34-0.49 for correctness, distractors and
relevance, which have little spread. Reviewer B scored correctness more harshly. Treat C6, C7 and C9 differences
between groups of under 0.3 as noise.

**Blinding**:

| Reviewer | Origin guesses made | Correct | Originals called past exam | PYQs called generated |
|---|---|---|---|---|
| A (Opus) | 160 | 160 | 0 | 0 |
| B (Sonnet) | 159 | 150 | 9 | 0 |

## Is the pipeline producing exam-standard questions consistently?

**No, not for JEE.** It produces *correct* questions consistently: the four checks (code-verified keys,
similarity screen, blind solve, review) keep keys right. It does not produce *exam-standard* questions
consistently, for reasons that trace back to how the questions were specified:

1. **Coverage quotas, not exam patterns, set the mix.** The plan required items for every topic, including the
   introduction and SI units, which the exams do not test directly. Those items were the weakest. The PYQ evidence
   (where JEE and NEET actually put their questions) was used for format, not for depth.
2. **One skill per question.** Each question was written around one skill from a list. Exam questions,
   especially JEE Advanced ones, combine a measurement skill with physics from another chapter, an unusual
   instrument, or a non-obvious step. 6 of 160 reviewer ratings called an original "multiconceptual", against 29
   of 86 for JEE Advanced.
3. **Hand-holding.** Our stems state conventions, add hints ("$g \propto T^{-2}$"), and use tidy numbers. That
   helps correctness, but it removes the decision the exam wants the student to make, and it is exactly what gave
   the questions away as generated.
4. **No difficulty target or calibration.** Difficulty was a label written by the author (L1-L5), never checked
   against PYQs. The labels were optimistic and compressed: items labelled L4 averaged 2.42 and the one L5 item 2.5, while L2 averaged 1.54 and L3 2.13.
5. **Per-item patching from single reviewer comments** introduced two of the defects found (t8-03, t8-08).

## Recommended changes to the pipeline

In order of expected effect:

1. **Specify each question from a PYQ-derived archetype, not a topic quota.** For each topic, list the
   archetypes the exams actually use (from the 86 PYQs: error through a function, error inside another chapter's
   experiment, express a quantity in chosen constants, non-standard vernier, zero-error reading with a figure),
   with a difficulty band per exam. Write against the archetype and band. Drop T1/T2 recall items, or cap them as
   NEET warm-ups.
2. **Require a cross-chapter or non-obvious element for JEE items.** For a JEE Advanced target: at least one of
   another chapter's physics, a non-standard instrument, a calculus-based error, or a modelling step. Reject drafts
   whose decision steps are all routine.
3. **Remove hand-holding by default.** State a convention only where omitting it makes the question ambiguous
   (checked by the blind solve); no hints; realistic numbers (measured-looking values, not round ones).
4. **Calibrate difficulty with a blind panel before acceptance.** Use this benchmark's rubric on every new
   batch, mixed blind with matched PYQs. Accept a question for an exam only if its rated difficulty and depth reach
   that exam's topic median. Keep the human (teacher) review for the final decision.
5. **De-duplicate by skill**: at most two questions per skill-and-format, unless the second is clearly harder.
6. **Do not patch from one reviewer's comment.** Route every fix through a second check (the t8-03 and t8-08
   regressions).
7. **Explanations**: require each solution to name the trap behind every distractor (missing in 6 of 80), and to
   use the database's four-part shape.
8. **Make the benchmark independent**: add a non-Claude reviewer and at least a sample of human teacher ratings,
   and improve the blinding (render all questions in one visual style) before treating authenticity scores as
   reliable.

## Prioritised revision plan for the current 80 (not applied)

| Priority | Action | Questions |
|---|---|---|
| 1 | Fix defects | t8-01 (caption), t8-03 (remove "(not 47)"), t8-08 (redesign the precision data), um10 (state the hidden zero), t3-07 (make it an MCQ) |
| 2 | Retire or demote to NEET warm-ups | the 12 T1/T2 items, plus t8-06 (backlash recall) |
| 3 | Consolidate repeats | keep the best 2 of the 7 accuracy/precision items (um08 and um20 score highest); keep 2 of the 6 unit-conversion items (t6-04 and um17 score highest); keep 3 of the 5 instrument-reading items |
| 4 | Raise to JEE Main/Advanced level (rewrite, same skill, harder archetype) | T5/T6 numerical items (t5-03, t6-02, t6-04, t6-09), T7 numerical (t7-01, t7-03, t7-05), T8 numerical (t8-03, t8-04, t8-08) |
| 5 | Fill archetype gaps (new questions) | error through a function; error in another chapter's experiment; quantities in chosen fundamental constants; non-standard verniers; Planck-type units |
| 6 | Complete the explanations | um05, um09, um10, t7-04, t8-02 (traps), then all 80 in the four-part shape |
| 7 | Keep as they are | the 22 that meet the JEE Main median and the strongest NEET items (`TABLES.md`) |

For the PYQ collection: correct the NEET 2026 Q.14 key status (provisional key wrong; answer 7.7), re-render the
JEE Advanced 2025 P1 Q.4 figure larger, and record the convention on JEE Advanced 2014 P1 Q.12.

## Files

| File | Contents |
|---|---|
| `RUBRIC.md` | criteria and anchors |
| `QUESTION_SCORES.md` | every question: both reviewers' means for C1-C10, quality, difficulty, category, exam fit, answer check, adjudication and solution notes |
| `question_scores.csv` | the same, with each reviewer's raw scores and issues |
| `TABLES.md` | aggregate, distribution, controlled, agreement, blinding and issue tables; the "meets standard" lists |
| `results.json` | everything, including every reviewer's per-criterion evidence text |
| `adjudication.json`, `solutions_check.json` | adjudication of 24 items; solution check of 80 |
| `analyze.py`, `build_tables.py` | rebuild the tables from the raw reviews |
| `raw/` | the blind pool, batches, private key/origin map and the 12 raw review files |
