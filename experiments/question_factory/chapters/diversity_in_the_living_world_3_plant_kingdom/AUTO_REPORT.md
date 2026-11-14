# Automatic run: 3: Plant Kingdom

**READY**

- branch `codex/qf-diversity_in_the_living_world_3_plant_kingdom-2026-11-13`, updated 2026-11-14 08:03
- 57 questions; blind solve agrees on 57; review: 57 ok, 0 fix, 0 drop
- questions per variant (sets): 1; fix rounds: 0; writing sessions: 1
- new figure tools waiting for Claude's review and promotion: alternating_generations, plant_body
- allowances at the start: Codex 5h 9% (resets Sat 14 Nov 02:29), week 54% (resets Mon 16 Nov 17:25); Gemini 5h 25% (resets Sat 14 Nov 02:22), week 20% (resets Fri 20 Nov 16:22)
- allowances now: Codex 5h 13% (resets Sat 14 Nov 12:34), week 82% (resets Mon 16 Nov 17:25); Gemini 5h 33% (resets Sat 14 Nov 09:51), week 34% (resets Fri 20 Nov 23:51)

## Steps

| time | step | result |
|---|---|---|
| 2026-11-13 23:03 | make | writing session 1: levels pass |
| 2026-11-13 23:04 | blind | blind solve: 57 agree, 0 disagree, 0 not answered |
| 2026-11-13 23:04 | export | render + export: 3 figures drawn into chapters/diversity_in_the_living_world_3_plant_kingdom/figs/ / 57 questions, 1 wordless solutions  , 0 figure requests / patterns.csv, 57 solutions (3 do not build: [('B2.2', ['question.figure: no figure tool called "plant_body" (see QXFigures.catalog(), or /notes/figures.html)']), ('C1.2', ['question.figure: no figure tool called "plant_body" (see QXFigures.catalog(), or /not |
| 2026-11-13 23:10 | review | Gemini reviewed 57 of 57: 57 ok, 0 fix, 0 drop |
| 2026-11-14 00:38 | benchmark | benchmark: realism 3.67 average over 57; 4 at 2 or below |
| 2026-11-14 00:40 | fix-realism | realism round: 4 questions rewritten in exam style |
| 2026-11-14 00:41 | blind | blind solve: 4 agree, 0 disagree, 0 not answered |
| 2026-11-14 00:41 | export | render + export: 3 figures drawn into chapters/diversity_in_the_living_world_3_plant_kingdom/figs/ / 57 questions, 1 wordless solutions  , 0 figure requests / 53 rows keep their earlier 'ok'; 4 need review / patterns.csv, 57 solutions (3 do not build: [('B2.2', ['question.figure: no figure tool called "plant_body" (see QXFigures.catalog(), or /notes/figures.html)']), ('C1.2', ['question.figure: no figure tool call |
| 2026-11-14 00:41 | review | Gemini reviewed 4 of 4: 4 ok, 0 fix, 0 drop |
| 2026-11-14 00:43 | benchmark | benchmark: realism 3.82 average over 57; 0 at 2 or below |

## Usage (every session)

| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |
|---|---|---|---|---|---|---|---|
| 2026-11-13 23:03 | codex | make | 18.2 | 5246k (5108k) | 40k | 24.0 % | 56.0 % |
| 2026-11-13 23:04 | codex | blind | 0.9 | 137k (115k) | 2k | 25.0 % | 56.0 % |
| 2026-11-13 23:05 | gemini | review 6 | 0.4 | 11k (0) | 6k | 28 % | 21 % |
| 2026-11-13 23:05 | gemini | review 6 | 0.4 | 11k (0) | 6k | 29 % | 21 % |
| 2026-11-13 23:06 | gemini | review 6 | 0.6 | 15k (9k) | 9k | 29 % | 21 % |
| 2026-11-13 23:06 | gemini | review 6 | 0.5 | 15k (9k) | 8k | 30 % | 21 % |
| 2026-11-13 23:07 | gemini | review 6 | 0.5 | 11k (0) | 8k | 30 % | 21 % |
| 2026-11-13 23:07 | gemini | review 6 | 0.4 | 11k (0) | 7k | 30 % | 21 % |
| 2026-11-13 23:08 | gemini | review 6 | 0.6 | 11k (0) | 9k | 30 % | 21 % |
| 2026-11-13 23:09 | gemini | review 6 | 0.5 | 11k (0) | 7k | 31 % | 21 % |
| 2026-11-13 23:09 | gemini | review 6 | 0.6 | 15k (9k) | 9k | 31 % | 21 % |
| 2026-11-13 23:10 | gemini | review 3 | 0.4 | 10k (0) | 5k | 31 % | 21 % |
| 2026-11-14 00:40 | codex | fix | 2.1 | 463k (423k) | 4k | 58.0 % | 61.0 % |
| 2026-11-14 00:41 | codex | blind | 0.3 | 88k (74k) | 549 | 59.0 % | 61.0 % |
| 2026-11-14 00:41 | gemini | review 4 | 0.4 | 11k (0) | 6k | 14 % | 5 % |

**codex**: 4 sessions, 22 minutes, 5934k input (5720k cached), 47k output

**gemini**: 11 sessions, 5 minutes, 130k input (26k cached), 80k output

## Next

1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.
2. The owner: `./qf.sh load diversity_in_the_living_world_3_plant_kingdom --batch <name> --prefix ABCD` (a dry run), then `--commit`.
