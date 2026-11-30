# Automatic run: Equilibrium

**NEEDS DECISION**: the reviewer's verdicts

- branch `codex/qf-chemistry_1_equilibrium-2026-11-29`, updated 2026-11-30 10:29
- 152 questions; blind solve agrees on 151; review: 151 ok, 1 fix, 0 drop
- questions per variant (sets): 2; fix rounds: 2; writing sessions: 1
- new figure tools waiting for Claude's review and promotion: none
- allowances at the start: Codex 5h 30% (resets Mon 30 Nov 03:03), week 12% (resets Sun 06 Dec 08:21); Gemini 5h 0% (resets Mon 30 Nov 03:11), week 7% (resets Sat 05 Dec 18:00)
- allowances now: Codex 5h 37% (resets Mon 30 Nov 13:07), week 43% (resets Sun 06 Dec 08:21); Gemini 5h 67% (resets Mon 30 Nov 13:11), week 55% (resets Sat 05 Dec 18:00)

## Disputes settled

- **A1.2**: Gemini's review passed the key Codex kept: At fixed temperature, the equilibrium vapour pressure of each pure condensed phase is independent of headspace volume as long as that phase remains. After isothermal expansion, evaporation or sublimation restores the original pressure, so option 4 is correct.
- **A2.4**: Gemini's review passed the key Codex kept: The gas forms in the stoichiometric mole ratio 2:1:1, so the partial pressures are P/2, P/4, and P/4. Omitting the pure solid gives Kp = (P/2)^2(P/4)(P/4) = P^4/64, option 1.
- **C2.11**: Gemini's review passed the key Codex kept: At equal 0.020 M concentration, the strong monoprotic acid HClO₄ has lower pH than weak propanoic acid; the propanoic acid solution is still acidic and thus below neutral KBr at 25°C, while NaOH is basic. Therefore the increasing order is P < S < R < Q (option 4). Option 2 puts the base at the lowest pH and the acid at the highest, so the disagreement does not reveal an ambiguity or key error.

## Disputed (Codex left these unchanged; Claude and the owner decide)

- **E2.2-s2**: reviewer: The provided answer (1) and explanation are mathematically and chemically incorrect:
1. For MX, s₁ = √(Ksp); for QY₂, s₂ = ∛(Ksp/4). For sparingly soluble salts where numerical Ksp < 1/16 (0.0625), s₂ > s₁ (e.g., if Ksp = 4.0 × 10⁻¹², s(MX) = 2.0 × 10⁻⁶ M while s(QY₂) = 1.0 × 10⁻⁴ M, so QY₂ is 50 times more soluble). The author inverted the inequality for fractions (mistakenly assuming x^(1/2) > x^(1/3) for x ≪ 1). Under no condition is option 1 correct for sparingly soluble salts.
2. In addition, Ksp values have different units (mol² L⁻² vs mol³ L⁻³). Without a specified numerical value or range, relative solubilities cannot strictly be determined (if Ksp > 0.0625, s(MX) > s(QY₂); if Ksp < 0.0625, s(QY₂) > s(MX)), which makes option 4 the only objectively true statement for the question as worded.
How to fix:
- Either set the correct answer to option 4 and explain that different stoichiometries have different dimensions and that the comparison depends on the numerical magnitude of Ksp.
- Or specify a numerical value in the stem (e.g., 'two sparingly soluble salts MX and QY₂ have Ksp = 4.0 × 10⁻¹²'), set the correct answer to option 3 ('The solubility of QY₂ is greater'), and correct the working in the explanation. — Codex: left unchanged without a reason

## Steps

| time | step | result |
|---|---|---|
| 2026-11-30 03:09 | make | writing session 1: levels pass |
| 2026-11-30 03:13 | blind | blind solve: 58 agree, 2 disagree, 0 not answered |
| 2026-11-30 03:14 | fix-blind | fix round 1 (the blind solve disagreed): 2 questions; unchanged (disputed): ['A1.2', 'A2.4'] |
| 2026-11-30 03:14 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 60 questions, 11 wordless solutions  , 0 figure requests / patterns.csv, 60 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 03:25 | review | Gemini reviewed 60 of 60: 59 ok, 1 fix, 0 drop |
| 2026-11-30 03:26 | fix-review | fix round 2 (the reviewer's verdicts): 1 questions; unchanged (disputed): [] |
| 2026-11-30 03:27 | blind | blind solve: 3 agree, 0 disagree, 0 not answered |
| 2026-11-30 03:27 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 60 questions, 11 wordless solutions  , 0 figure requests / 59 rows keep their earlier 'ok'; 1 need review / patterns.csv, 60 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 03:27 | review | Gemini reviewed 1 of 1: 1 ok, 0 fix, 0 drop |
| 2026-11-30 03:57 | benchmark | benchmark: realism 3.25 average over 60; 3 at 2 or below |
| 2026-11-30 04:07 | extend | map extended for 307 uncovered real questions (34 kinds) |
| 2026-11-30 04:19 | blind | blind solve: 15 agree, 1 disagree, 0 not answered |
| 2026-11-30 04:21 | fix-blind | fix round 1 (the blind solve disagreed): 1 questions; unchanged (disputed): ['C2.11'] |
| 2026-11-30 04:22 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 76 questions, 18 wordless solutions  , 0 figure requests / 60 rows keep their earlier 'ok'; 16 need review / patterns.csv, 76 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 04:24 | review | Gemini reviewed 16 of 16: 16 ok, 0 fix, 0 drop |
| 2026-11-30 04:32 | benchmark | benchmark: realism 3.33 average over 76; 4 at 2 or below |
| 2026-11-30 04:35 | fix-realism | realism round: 4 questions rewritten in exam style |
| 2026-11-30 04:36 | blind | blind solve: 5 agree, 0 disagree, 0 not answered |
| 2026-11-30 04:36 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 76 questions, 18 wordless solutions  , 0 figure requests / 72 rows keep their earlier 'ok'; 4 need review / patterns.csv, 76 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 04:37 | review | Gemini reviewed 4 of 4: 4 ok, 0 fix, 0 drop |
| 2026-11-30 04:40 | benchmark | benchmark: realism 3.41 average over 76; 1 at 2 or below |
| 2026-11-30 05:07 | more | set 2, writing session 1: not complete yet (+58 questions) |
| 2026-11-30 08:17 | blind | blind solve: 52 agree, 6 disagree, 0 not answered / again with the stronger model: 1 agree, 5 disagree, 0 not answered |
| 2026-11-30 08:19 | fix-blind | fix round 1 (the blind solve disagreed): 5 questions; unchanged (disputed): ['E2.2-s2'] |
| 2026-11-30 08:19 | blind | blind solve: 4 agree, 1 disagree, 0 not answered |
| 2026-11-30 08:20 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 134 questions, 20 wordless solutions  , 0 figure requests / 76 rows keep their earlier 'ok'; 58 need review / patterns.csv, 134 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 08:53 | review | Gemini reviewed 58 of 58: 42 ok, 16 fix, 0 drop |
| 2026-11-30 08:56 | fix-review | fix round 2 (the reviewer's verdicts): 15 questions; unchanged (disputed): [] |
| 2026-11-30 08:56 | blind | blind solve: 7 agree, 1 disagree, 0 not answered |
| 2026-11-30 08:57 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 134 questions, 20 wordless solutions  , 0 figure requests / 118 rows keep their earlier 'ok'; 16 need review / patterns.csv, 134 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 09:11 | review | Gemini reviewed 15 of 15: 6 ok, 9 fix, 0 drop |
| 2026-11-30 09:20 | fix-review | fix round 3 (the reviewer's verdicts): 9 questions; unchanged (disputed): [] |
| 2026-11-30 09:21 | blind | blind solve: 4 agree, 1 disagree, 0 not answered |
| 2026-11-30 09:22 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 137 questions, 23 wordless solutions  , 0 figure requests / 124 rows keep their earlier 'ok'; 13 need review / patterns.csv, 137 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 09:23 | review | Gemini reviewed 12 of 12: 12 ok, 0 fix, 0 drop |
| 2026-11-30 09:37 | benchmark | benchmark: realism 3.35 average over 137; 13 at 2 or below / by set: set 1 3.41, set 2 3.28 |
| 2026-11-30 09:46 | fix-realism | realism round: 12 questions rewritten in exam style |
| 2026-11-30 09:47 | blind | blind solve: 13 agree, 1 disagree, 0 not answered |
| 2026-11-30 09:47 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 138 questions, 24 wordless solutions  , 0 figure requests / 124 rows keep their earlier 'ok'; 14 need review / patterns.csv, 138 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 09:49 | review | Gemini reviewed 13 of 13: 13 ok, 0 fix, 0 drop |
| 2026-11-30 09:53 | benchmark | benchmark: realism 3.54 average over 138; 1 at 2 or below / by set: set 1 3.41, set 2 3.71 |
| 2026-11-30 10:06 | more | set 2, writing session 2: written and checked (+14 questions) |
| 2026-11-30 10:07 | blind | blind solve: 13 agree, 2 disagree, 0 not answered |
| 2026-11-30 10:09 | fix-blind | fix round 1 (the blind solve disagreed): 1 questions; unchanged (disputed): [] |
| 2026-11-30 10:09 | blind | blind solve: 1 agree, 1 disagree, 0 not answered |
| 2026-11-30 10:10 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 152 questions, 36 wordless solutions  , 0 figure requests / 137 rows keep their earlier 'ok'; 15 need review / patterns.csv, 152 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 10:18 | review | Gemini reviewed 14 of 14: 13 ok, 1 fix, 0 drop |
| 2026-11-30 10:20 | fix-review | fix round 2 (the reviewer's verdicts): 1 questions; unchanged (disputed): [] |
| 2026-11-30 10:20 | blind | blind solve: 1 agree, 1 disagree, 0 not answered |
| 2026-11-30 10:21 | export | render + export: 0 figures drawn into chapters/chemistry_1_equilibrium/figs/ / 152 questions, 36 wordless solutions  , 0 figure requests / 150 rows keep their earlier 'ok'; 2 need review / patterns.csv, 152 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-30 10:22 | review | Gemini reviewed 1 of 1: 1 ok, 0 fix, 0 drop |
| 2026-11-30 10:29 | benchmark | benchmark: realism 3.52 average over 152; 1 at 2 or below / by set: set 1 3.41, set 2 3.63 |

## Usage (every session)

| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |
|---|---|---|---|---|---|---|---|
| 2026-11-29 23:07 | codex | make [gpt-6.1-sol high] | 27.8 | 0 (0) | 0 | 98.0 % | 23.0 % |
| 2026-11-30 03:09 | codex | make [gpt-6.1-sol high] | 4.1 | 1284k (1168k) | 9k | 28.0 % | 28.0 % |
| 2026-11-30 03:13 | codex | blind [gpt-6-luna high] | 3.3 | 283k (243k) | 10k | 34.0 % | 29.0 % |
| 2026-11-30 03:14 | codex | fix [gpt-6-luna medium] | 0.9 | 273k (241k) | 2k | 36.0 % | 29.0 % |
| 2026-11-30 03:15 | gemini | review 6 | 0.7 | 11k (0) | 10k | 1 % | 17 % |
| 2026-11-30 03:16 | gemini | review 6 | 0.9 | 12k (0) | 14k | 2 % | 17 % |
| 2026-11-30 03:17 | gemini | review 6 | 0.8 | 12k (0) | 9k | 2 % | 18 % |
| 2026-11-30 03:18 | gemini | review 6 | 0.7 | 11k (0) | 10k | 4 % | 18 % |
| 2026-11-30 03:18 | gemini | review 6 | 0.7 | 12k (0) | 8k | 4 % | 18 % |
| 2026-11-30 03:20 | gemini | review 6 | 1.8 | 24k (32k) | 24k | 6 % | 18 % |
| 2026-11-30 03:21 | gemini | review 6 | 0.9 | 12k (0) | 13k | 6 % | 19 % |
| 2026-11-30 03:23 | gemini | review 6 | 2.3 | 12k (0) | 15k | 7 % | 19 % |
| 2026-11-30 03:24 | gemini | review 6 | 0.7 | 12k (0) | 10k | 8 % | 19 % |
| 2026-11-30 03:25 | gemini | review 6 | 1.2 | 12k (0) | 17k | 9 % | 19 % |
| 2026-11-30 03:26 | codex | fix [gpt-6-luna medium] | 0.6 | 130k (111k) | 999 | 41.0 % | 30.0 % |
| 2026-11-30 03:27 | codex | blind [gpt-6-luna high] | 0.4 | 115k (99k) | 910 | 41.0 % | 30.0 % |
| 2026-11-30 03:27 | gemini | review 1 | 0.4 | 10k (0) | 4k | 12 % | 20 % |
| 2026-11-30 03:29 | gemini | coverage [gemini-3.8-flash-low] | 1.7 | 0 (0) | 0 | 17 % | 21 % |
| 2026-11-30 03:57 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 27.7 | 0 (0) | 0 | 62 % | 32 % |
| 2026-11-30 04:07 | codex | make-extend [gpt-6.1-sol high] | 10.2 | 2512k (2423k) | 27k | 69.0 % | 34.0 % |
| 2026-11-30 04:19 | codex | blind [gpt-6-luna high] | 11.6 | 184k (170k) | 7k | 78.0 % | 36.0 % |
| 2026-11-30 04:21 | codex | fix [gpt-6-luna medium] | 1.9 | 228k (210k) | 2k | 78.0 % | 36.0 % |
| 2026-11-30 04:22 | gemini | review 6 | 0.4 | 12k (0) | 9k | 70 % | 34 % |
| 2026-11-30 04:24 | gemini | review 6 | 1.4 | 12k (0) | 19k | 71 % | 34 % |
| 2026-11-30 04:24 | gemini | review 4 | 0.7 | 11k (0) | 8k | 71 % | 34 % |
| 2026-11-30 04:26 | gemini | coverage [gemini-3.8-flash-low] | 1.9 | 0 (0) | 0 | 75 % | 35 % |
| 2026-11-30 04:32 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 5.9 | 0 (0) | 0 | 80 % | 36 % |
| 2026-11-30 04:35 | codex | fix-realism [gpt-6.1-sol high] | 2.7 | 663k (597k) | 6k | 82.0 % | 36.0 % |
| 2026-11-30 04:36 | codex | blind [gpt-6-luna high] | 0.5 | 89k (73k) | 1k | 83.0 % | 36.0 % |
| 2026-11-30 04:37 | gemini | review 4 | 0.6 | 11k (0) | 9k | 81 % | 37 % |
| 2026-11-30 04:40 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 3.4 | 0 (0) | 0 | 83 % | 38 % |
| 2026-11-30 05:07 | codex | more-s2 [gpt-6-luna high] | 26.1 | 5032k (4893k) | 62k | 86.0 % | 37.0 % |
| 2026-11-30 08:10 | codex | blind [gpt-6-luna high] | 2.7 | 284k (221k) | 7k | 2.0 % | 37.0 % |
| 2026-11-30 08:17 | codex | blind [gpt-6.1-terra medium] | 6.7 | 91k (83k) | 789 | 3.0 % | 38.0 % |
| 2026-11-30 08:19 | codex | fix [gpt-6-luna medium] | 1.6 | 279k (258k) | 3k | 3.0 % | 38.0 % |
| 2026-11-30 08:19 | codex | blind [gpt-6.1-terra medium] | 0.4 | 91k (68k) | 588 | 4.0 % | 38.0 % |
| 2026-11-30 08:28 | gemini | review 6 | 7.8 | 11k (0) | 120k | 20 % | 44 % |
| 2026-11-30 08:31 | gemini | review 6 | 2.9 | 11k (0) | 28k | 26 % | 45 % |
| 2026-11-30 08:34 | gemini | review 6 | 3.3 | 11k (0) | 53k | 28 % | 46 % |
| 2026-11-30 08:36 | gemini | review 6 | 1.9 | 11k (0) | 30k | 30 % | 46 % |
| 2026-11-30 08:41 | gemini | review 6 | 4.7 | 44k (51k) | 75k | 31 % | 46 % |
| 2026-11-30 08:42 | gemini | review 6 | 1.2 | 11k (0) | 17k | 32 % | 46 % |
| 2026-11-30 08:45 | gemini | review 6 | 2.8 | 11k (0) | 47k | 33 % | 47 % |
| 2026-11-30 08:46 | gemini | review 6 | 1.2 | 11k (0) | 17k | 35 % | 47 % |
| 2026-11-30 08:49 | gemini | review 6 | 3.1 | 11k (0) | 43k | 37 % | 48 % |
| 2026-11-30 08:53 | gemini | review 4 | 3.2 | 11k (0) | 50k | 38 % | 48 % |
| 2026-11-30 08:56 | codex | fix [gpt-6-luna medium] | 2.9 | 793k (755k) | 6k | 15.0 % | 39.0 % |
| 2026-11-30 08:56 | codex | blind [gpt-6.1-terra medium] | 0.4 | 92k (70k) | 785 | 15.0 % | 40.0 % |
| 2026-11-30 09:05 | gemini | review 6 | 8.4 | 48k (12k) | 110k | 41 % | 49 % |
| 2026-11-30 09:09 | gemini | review 6 | 4.1 | 32k (11k) | 57k | 44 % | 49 % |
| 2026-11-30 09:11 | gemini | review 3 | 1.3 | 11k (0) | 20k | 44 % | 49 % |
| 2026-11-30 09:20 | codex | fix [gpt-6.1-sol medium] | 9.1 | 548k (500k) | 6k | 22.0 % | 40.0 % |
| 2026-11-30 09:21 | codex | blind [gpt-6.1-terra medium] | 1.0 | 151k (140k) | 2k | 23.0 % | 41.0 % |
| 2026-11-30 09:22 | gemini | review 6 | 0.7 | 11k (0) | 9k | 51 % | 52 % |
| 2026-11-30 09:23 | gemini | review 6 | 0.9 | 12k (0) | 13k | 51 % | 52 % |
| 2026-11-30 09:37 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 13.8 | 0 (0) | 0 | 60 % | 54 % |
| 2026-11-30 09:46 | codex | fix-realism [gpt-6.1-sol high] | 8.1 | 1953k (1882k) | 19k | 32.0 % | 42.0 % |
| 2026-11-30 09:47 | codex | blind [gpt-6.1-terra medium] | 1.1 | 156k (144k) | 2k | 32.0 % | 42.0 % |
| 2026-11-30 09:48 | gemini | review 6 | 0.8 | 12k (0) | 11k | 60 % | 54 % |
| 2026-11-30 09:49 | gemini | review 6 | 0.9 | 12k (0) | 14k | 61 % | 54 % |
| 2026-11-30 09:49 | gemini | review 1 | 0.3 | 10k (0) | 3k | 61 % | 54 % |
| 2026-11-30 09:53 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 3.2 | 0 (0) | 0 | 62 % | 54 % |
| 2026-11-30 10:06 | codex | more-s2 [gpt-6-luna high] | 12.8 | 3611k (3403k) | 31k | 33.0 % | 42.0 % |
| 2026-11-30 10:07 | codex | blind [gpt-6.1-terra medium] | 1.2 | 158k (135k) | 3k | 34.0 % | 42.0 % |
| 2026-11-30 10:09 | codex | fix [gpt-6.1-sol medium] | 1.1 | 216k (193k) | 1k | 35.0 % | 43.0 % |
| 2026-11-30 10:09 | codex | blind [gpt-6.1-terra medium] | 0.4 | 90k (69k) | 517 | 35.0 % | 43.0 % |
| 2026-11-30 10:14 | gemini | review 6 | 4.6 | 12k (0) | 76k | 63 % | 54 % |
| 2026-11-30 10:16 | gemini | review 6 | 1.9 | 12k (0) | 22k | 64 % | 54 % |
| 2026-11-30 10:18 | gemini | review 2 | 2.0 | 11k (0) | 28k | 65 % | 54 % |
| 2026-11-30 10:20 | codex | fix [gpt-6.1-sol medium] | 1.1 | 212k (171k) | 2k | 37.0 % | 43.0 % |
| 2026-11-30 10:20 | codex | blind [gpt-6.1-terra medium] | 0.4 | 90k (81k) | 539 | 37.0 % | 43.0 % |
| 2026-11-30 10:22 | gemini | review 1 | 0.6 | 10k (0) | 8k | 65 % | 54 % |
| 2026-11-30 10:29 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 7.3 | 0 (0) | 0 | 68 % | 55 % |

**codex**: 28 sessions, 141 minutes, 19607k input (18400k cached), 213k output

**gemini**: 45 sessions, 138 minutes, 525k input (106k cached), 1033k output

## Next

1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.
2. The owner: `./qf.sh load chemistry_1_equilibrium --batch <name> --prefix ABCD` (a dry run), then `--commit`.
