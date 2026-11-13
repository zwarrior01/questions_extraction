# Automatic run: Thermal Properties of Matter

**READY**

- branch `codex/qf-physics_thermal_properties_of_matter-2026-11-13`, updated 2026-11-13 23:19
- 80 questions; blind solve agrees on 80; review: 80 ok, 0 fix, 0 drop
- questions per variant (sets): 1; fix rounds: 0; writing sessions: 1
- new figure tools waiting for Claude's review and promotion: none
- allowances at the start: Codex 5h 63% (resets Fri 13 Nov 21:27), week 50% (resets Mon 16 Nov 17:25); Gemini 5h 28% (resets Fri 13 Nov 21:22), week 9% (resets Fri 20 Nov 16:22)
- allowances now: Codex 5h 29% (resets Sat 14 Nov 02:29), week 57% (resets Mon 16 Nov 17:25); Gemini 5h 36% (resets Sat 14 Nov 02:22), week 23% (resets Fri 20 Nov 16:22)

## Steps

| time | step | result |
|---|---|---|
| 2026-11-13 21:42 | make | writing session 1: levels pass |
| 2026-11-13 21:50 | blind | blind solve: 80 agree, 0 disagree, 0 not answered |
| 2026-11-13 21:50 | export | render + export: 5 figures drawn into chapters/physics_thermal_properties_of_matter/figs/ / 80 questions, 36 wordless solutions  , 0 figure requests / patterns.csv, 80 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-13 22:03 | review | Gemini reviewed 80 of 80: 80 ok, 0 fix, 0 drop |
| 2026-11-13 23:11 | benchmark | benchmark: realism 3.21 average over 80; 8 at 2 or below |
| 2026-11-13 23:14 | fix-realism | realism round: 8 questions rewritten in exam style |
| 2026-11-13 23:15 | blind | blind solve: 8 agree, 0 disagree, 0 not answered |
| 2026-11-13 23:15 | export | render + export: 5 figures drawn into chapters/physics_thermal_properties_of_matter/figs/ / 80 questions, 37 wordless solutions  , 0 figure requests / 72 rows keep their earlier 'ok'; 8 need review / patterns.csv, 80 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-13 23:16 | review | Gemini reviewed 8 of 8: 8 ok, 0 fix, 0 drop |
| 2026-11-13 23:19 | benchmark | benchmark: realism 3.38 average over 80; 0 at 2 or below |

## Usage (every session)

| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |
|---|---|---|---|---|---|---|---|
| 2026-11-13 21:42 | codex | make | 34.1 | 4842k (4694k) | 57k | 6.0 % | 53.0 % |
| 2026-11-13 21:50 | codex | blind | 7.6 | 361k (327k) | 7k | 9.0 % | 54.0 % |
| 2026-11-13 21:51 | gemini | review 6 | 0.8 | 15k (9k) | 11k | 13 % | 16 % |
| 2026-11-13 21:52 | gemini | review 6 | 0.5 | 11k (0) | 9k | 13 % | 16 % |
| 2026-11-13 21:53 | gemini | review 6 | 0.7 | 11k (0) | 12k | 13 % | 16 % |
| 2026-11-13 21:54 | gemini | review 6 | 1.0 | 15k (9k) | 18k | 14 % | 16 % |
| 2026-11-13 21:55 | gemini | review 6 | 0.8 | 11k (0) | 15k | 14 % | 16 % |
| 2026-11-13 21:56 | gemini | review 6 | 0.9 | 11k (0) | 17k | 14 % | 16 % |
| 2026-11-13 21:57 | gemini | review 6 | 1.5 | 15k (9k) | 25k | 14 % | 16 % |
| 2026-11-13 21:58 | gemini | review 6 | 0.7 | 11k (0) | 11k | 15 % | 16 % |
| 2026-11-13 21:59 | gemini | review 6 | 0.7 | 11k (0) | 12k | 15 % | 15 % |
| 2026-11-13 22:00 | gemini | review 6 | 0.8 | 11k (0) | 13k | 15 % | 15 % |
| 2026-11-13 22:00 | gemini | review 6 | 0.7 | 11k (0) | 11k | 15 % | 15 % |
| 2026-11-13 22:02 | gemini | review 6 | 1.3 | 15k (9k) | 21k | 15 % | 16 % |
| 2026-11-13 22:03 | gemini | review 6 | 1.3 | 15k (9k) | 20k | 15 % | 16 % |
| 2026-11-13 22:03 | gemini | review 2 | 0.6 | 10k (0) | 8k | 15 % | 16 % |
| 2026-11-13 23:14 | codex | fix | 2.9 | 894k (846k) | 6k | 28.0 % | 57.0 % |
| 2026-11-13 23:15 | codex | blind | 0.7 | 119k (103k) | 2k | 29.0 % | 57.0 % |
| 2026-11-13 23:16 | gemini | review 6 | 0.7 | 11k (0) | 13k | 35 % | 22 % |
| 2026-11-13 23:16 | gemini | review 2 | 0.4 | 10k (0) | 6k | 35 % | 22 % |

**codex**: 4 sessions, 45 minutes, 6216k input (5971k cached), 72k output

**gemini**: 16 sessions, 13 minutes, 196k input (44k cached), 220k output

## Next

1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.
2. The owner: `./qf.sh load physics_thermal_properties_of_matter --batch <name> --prefix ABCD` (a dry run), then `--commit`.
