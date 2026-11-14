# Automatic run: Thermodynamics

**READY**: the blind solve disagreed

- branch `codex/qf-physics_thermodynamics-2026-11-14`, updated 2026-11-14 19:34
- 136 questions; blind solve agrees on 136; review: 136 ok, 0 fix, 0 drop
- questions per variant (sets): 2; fix rounds: 1; writing sessions: 1
- new figure tools waiting for Claude's review and promotion: none
- allowances at the start: Codex 5h 34% (resets Sat 14 Nov 07:32), week 71% (resets Mon 16 Nov 17:25); Gemini 5h 72% (resets Sat 14 Nov 04:51), week 21% (resets Fri 20 Nov 23:51)
- allowances now: Codex 5h 18% (resets Sat 14 Nov 23:27), week 13% (resets Sat 21 Nov 13:27); Gemini 5h 36% (resets Sat 14 Nov 19:51), week 54% (resets Fri 20 Nov 23:51)

## Disputes settled

- **B2.2**: Gemini's review passed the key Codex kept: Work by the gas is ∫ from V₀ to 3V₀ of bV dV = (b/2)(9V₀²−V₀²) = 4bV₀², the keyed option.
- **E1.1**: Gemini's review passed the key Codex kept: A→B→C→A is clockwise. Its enclosed triangular area is ½(6−2) kPa × (5−1) L = 8 J, positive for work by the gas; 16 J is the bounding rectangle.
- **E1.2**: Gemini's review passed the key Codex kept: The plotted A→B→C→D→A path is clockwise, so work by the gas is positive: π(2 kPa)(2 L) = 12.56 J, rounded to 12.6 J.
- **E2.1**: Gemini's review passed the key Codex kept: The plotted p curve lies below q during expansion. A reversible ideal-gas adiabat has PV^γ constant with γ>1 and falls faster than an isotherm, so p is adiabatic and q is isothermal.

## Steps

| time | step | result |
|---|---|---|
| 2026-11-14 04:14 | make | writing session 1: levels pass |
| 2026-11-14 04:20 | blind | blind solve: 64 agree, 4 disagree, 0 not answered |
| 2026-11-14 04:20 | fix-blind | fix round 1 (the blind solve disagreed): 4 questions; unchanged (disputed): ['B2.2', 'E1.1', 'E1.2', 'E2.1'] |
| 2026-11-14 04:21 | export | render + export: 11 figures drawn into chapters/physics_thermodynamics/figs/ / 68 questions, 24 wordless solutions  , 0 figure requests / patterns.csv, 68 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-14 04:36 | review | Gemini reviewed 68 of 68: 68 ok, 0 fix, 0 drop |
| 2026-11-14 05:41 | benchmark | benchmark: realism 3.34 average over 68; 3 at 2 or below |
| 2026-11-14 05:44 | fix-realism | realism round: 3 questions rewritten in exam style |
| 2026-11-14 05:46 | blind | blind solve: 7 agree, 0 disagree, 0 not answered |
| 2026-11-14 05:46 | export | render + export: 11 figures drawn into chapters/physics_thermodynamics/figs/ / 68 questions, 24 wordless solutions  , 0 figure requests / 65 rows keep their earlier 'ok'; 3 need review / patterns.csv, 68 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-14 05:47 | review | Gemini reviewed 3 of 3: 3 ok, 0 fix, 0 drop |
| 2026-11-14 05:51 | benchmark | benchmark: realism 3.46 average over 68; 0 at 2 or below |
| 2026-11-14 18:24 | more | set 2, writing session 1: not complete yet (+9 questions) |
| 2026-11-14 18:25 | blind | blind solve: 9 agree, 0 disagree, 0 not answered |
| 2026-11-14 18:25 | export | render + export: 11 figures drawn into chapters/physics_thermodynamics/figs/ / 77 questions, 24 wordless solutions  , 0 figure requests / 68 rows keep their earlier 'ok'; 9 need review / patterns.csv, 77 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-14 18:26 | review | Gemini reviewed 9 of 9: 9 ok, 0 fix, 0 drop |
| 2026-11-14 18:31 | benchmark | benchmark: realism 3.52 average over 77; 0 at 2 or below / by set: set 1 3.46, set 2 4.00 |
| 2026-11-14 18:59 | more | set 2, writing session 2: written and checked (+59 questions) |
| 2026-11-14 19:03 | blind | blind solve: 58 agree, 1 disagree, 0 not answered |
| 2026-11-14 19:04 | fix-blind | fix round 1 (the blind solve disagreed): 1 questions; unchanged (disputed): [] |
| 2026-11-14 19:05 | blind | blind solve: 1 agree, 0 disagree, 0 not answered |
| 2026-11-14 19:05 | export | render + export: 23 figures drawn into chapters/physics_thermodynamics/figs/ / 136 questions, 47 wordless solutions  , 0 figure requests / 77 rows keep their earlier 'ok'; 59 need review / patterns.csv, 136 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-14 19:24 | review | Gemini reviewed 59 of 59: 59 ok, 0 fix, 0 drop |
| 2026-11-14 19:34 | benchmark | benchmark: realism 3.71 average over 136; 0 at 2 or below / by set: set 1 3.46, set 2 3.96 |

## Usage (every session)

| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |
|---|---|---|---|---|---|---|---|
| 2026-11-14 04:14 | codex | make [gpt-6.1-sol high] | 26.4 | 4078k (3942k) | 42k | 48.0 % | 73.0 % |
| 2026-11-14 04:19 | codex | blind [gpt-6-luna high] | 5.1 | 376k (339k) | 10k | 48.0 % | 73.0 % |
| 2026-11-14 04:20 | codex | fix [gpt-6.1-terra medium] | 0.5 | 164k (149k) | 1k | 49.0 % | 73.0 % |
| 2026-11-14 04:22 | gemini | review 6 | 1.1 | 14k (11k) | 18k | 77 % | 22 % |
| 2026-11-14 04:23 | gemini | review 6 | 0.8 | 15k (9k) | 12k | 77 % | 22 % |
| 2026-11-14 04:24 | gemini | review 6 | 1.4 | 17k (20k) | 18k | 78 % | 23 % |
| 2026-11-14 04:26 | gemini | review 6 | 1.4 | 11k (0) | 24k | 78 % | 23 % |
| 2026-11-14 04:27 | gemini | review 6 | 0.7 | 11k (0) | 12k | 78 % | 23 % |
| 2026-11-14 04:29 | gemini | review 6 | 2.4 | 11k (0) | 43k | 78 % | 23 % |
| 2026-11-14 04:30 | gemini | review 6 | 1.5 | 14k (11k) | 27k | 78 % | 23 % |
| 2026-11-14 04:32 | gemini | review 6 | 1.2 | 15k (11k) | 19k | 78 % | 22 % |
| 2026-11-14 04:32 | gemini | review 6 | 0.5 | 11k (0) | 8k | 78 % | 22 % |
| 2026-11-14 04:33 | gemini | review 6 | 0.9 | 11k (0) | 16k | 78 % | 22 % |
| 2026-11-14 04:34 | gemini | review 6 | 0.8 | 15k (9k) | 13k | 79 % | 23 % |
| 2026-11-14 04:36 | gemini | review 2 | 0.4 | 10k (0) | 5k | 79 % | 22 % |
| 2026-11-14 05:44 | codex | fix-realism [gpt-6.1-sol high] | 3.0 | 647k (611k) | 6k | 70.0 % | 76.0 % |
| 2026-11-14 05:46 | codex | blind [gpt-6-luna high] | 1.1 | 91k (66k) | 3k | 70.0 % | 76.0 % |
| 2026-11-14 05:47 | gemini | review 3 | 0.5 | 11k (0) | 9k | 20 % | 30 % |
| 2026-11-14 18:24 | codex | more-s2 [gpt-6.1-terra high] | 2.5 | 869k (834k) | 6k | 66.0 % | 10.0 % |
| 2026-11-14 18:25 | codex | blind [gpt-6-luna high] | 0.6 | 114k (98k) | 2k | 67.0 % | 10.0 % |
| 2026-11-14 18:26 | gemini | review 6 | 0.5 | 11k (0) | 8k | 25 % | 49 % |
| 2026-11-14 18:26 | gemini | review 3 | 0.4 | 10k (0) | 5k | 25 % | 50 % |
| 2026-11-14 18:31 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 5.0 | 0 (0) | 0 | 26 % | 50 % |
| 2026-11-14 18:59 | codex | more-s2 [gpt-6.1-terra high] | 27.4 | 7188k (7114k) | 43k | 17.0 % | 13.0 % |
| 2026-11-14 19:03 | codex | blind [gpt-6-luna high] | 4.2 | 608k (557k) | 13k | 18.0 % | 13.0 % |
| 2026-11-14 19:04 | codex | fix [gpt-6.1-terra medium] | 0.7 | 177k (165k) | 1k | 18.0 % | 13.0 % |
| 2026-11-14 19:05 | codex | blind [gpt-6-luna high] | 0.3 | 73k (61k) | 671 | 18.0 % | 13.0 % |
| 2026-11-14 19:07 | gemini | review 6 | 1.2 | 14k (11k) | 17k | 30 % | 51 % |
| 2026-11-14 19:09 | gemini | review 6 | 1.8 | 16k (11k) | 24k | 31 % | 51 % |
| 2026-11-14 19:13 | gemini | review 6 | 4.5 | 15k (9k) | 50k | None % | None % |
| 2026-11-14 19:14 | gemini | review 6 | 1.1 | 11k (0) | 15k | 31 % | 52 % |
| 2026-11-14 19:15 | gemini | review 6 | 0.8 | 11k (0) | 11k | 31 % | 51 % |
| 2026-11-14 19:18 | gemini | review 6 | 2.7 | 14k (11k) | 38k | 31 % | 52 % |
| 2026-11-14 19:21 | gemini | review 6 | 2.9 | 15k (11k) | 41k | 32 % | 52 % |
| 2026-11-14 19:22 | gemini | review 6 | 1.1 | 11k (0) | 15k | 32 % | 52 % |
| 2026-11-14 19:23 | gemini | review 6 | 0.7 | 11k (0) | 8k | 32 % | 52 % |
| 2026-11-14 19:24 | gemini | review 5 | 1.0 | 14k (9k) | 14k | 32 % | 52 % |
| 2026-11-14 19:34 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 9.9 | 0 (0) | 0 | 36 % | 54 % |

**codex**: 11 sessions, 72 minutes, 14384k input (13937k cached), 127k output

**gemini**: 27 sessions, 47 minutes, 317k input (132k cached), 470k output

## Next

1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.
2. The owner: `./qf.sh load physics_thermodynamics --batch <name> --prefix ABCD` (a dry run), then `--commit`.
