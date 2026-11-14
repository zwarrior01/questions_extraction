# Automatic run: 1. The Living World

**READY**

- branch `codex/qf-diversity_in_the_living_world_1_the_living_world-2026-11-14`, updated 2026-11-14 04:33
- 55 questions; blind solve agrees on 55; review: 55 ok, 0 fix, 0 drop
- questions per variant (sets): 1; fix rounds: 0; writing sessions: 1
- new figure tools waiting for Claude's review and promotion: none
- allowances at the start: Codex 5h 17% (resets Sat 14 Nov 07:32), week 68% (resets Mon 16 Nov 17:25); Gemini 5h 49% (resets Sat 14 Nov 04:51), week 15% (resets Fri 20 Nov 23:51)
- allowances now: Codex 5h 52% (resets Sat 14 Nov 07:32), week 74% (resets Mon 16 Nov 17:25); Gemini 5h 78% (resets Sat 14 Nov 04:51), week 22% (resets Fri 20 Nov 23:51)

## Steps

| time | step | result |
|---|---|---|
| 2026-11-14 03:15 | make | writing session 1: levels pass |
| 2026-11-14 03:16 | blind | blind solve: 55 agree, 0 disagree, 0 not answered |
| 2026-11-14 03:17 | export | render + export: 0 figures drawn into chapters/diversity_in_the_living_world_1_the_living_world/figs/ / 55 questions, 2 wordless solutions  , 0 figure requests / patterns.csv, 55 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-14 03:22 | review | Gemini reviewed 55 of 55: 55 ok, 0 fix, 0 drop |
| 2026-11-14 04:23 | benchmark | benchmark: realism 3.02 average over 55; 5 at 2 or below |
| 2026-11-14 04:26 | fix-realism | realism round: 5 questions rewritten in exam style |
| 2026-11-14 04:27 | blind | blind solve: 5 agree, 0 disagree, 0 not answered |
| 2026-11-14 04:27 | export | render + export: 0 figures drawn into chapters/diversity_in_the_living_world_1_the_living_world/figs/ / 55 questions, 2 wordless solutions  , 0 figure requests / 50 rows keep their earlier 'ok'; 5 need review / patterns.csv, 55 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-14 04:28 | review | Gemini reviewed 5 of 5: 5 ok, 0 fix, 0 drop |
| 2026-11-14 04:33 | benchmark | benchmark: realism 3.20 average over 55; 0 at 2 or below |

## Usage (every session)

| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |
|---|---|---|---|---|---|---|---|
| 2026-11-14 03:14 | codex | make [gpt-6.1-sol high] | 15.0 | 3003k (2872k) | 28k | 30.0 % | 70.0 % |
| 2026-11-14 03:16 | codex | blind [gpt-6-luna high] | 1.8 | 238k (210k) | 4k | 30.0 % | 70.0 % |
| 2026-11-14 03:17 | gemini | review 6 | 0.4 | 11k (0) | 5k | 54 % | 16 % |
| 2026-11-14 03:18 | gemini | review 6 | 0.5 | 11k (0) | 7k | 55 % | 16 % |
| 2026-11-14 03:18 | gemini | review 6 | 0.5 | 11k (0) | 7k | 55 % | 17 % |
| 2026-11-14 03:19 | gemini | review 6 | 0.5 | 11k (0) | 7k | 56 % | 17 % |
| 2026-11-14 03:19 | gemini | review 6 | 0.5 | 11k (0) | 8k | 56 % | 17 % |
| 2026-11-14 03:20 | gemini | review 6 | 0.5 | 11k (0) | 6k | 56 % | 17 % |
| 2026-11-14 03:21 | gemini | review 6 | 0.5 | 11k (0) | 8k | 56 % | 17 % |
| 2026-11-14 03:21 | gemini | review 6 | 0.7 | 11k (0) | 9k | 57 % | 18 % |
| 2026-11-14 03:22 | gemini | review 6 | 0.5 | 11k (0) | 7k | 58 % | 17 % |
| 2026-11-14 03:22 | gemini | review 1 | 0.2 | 10k (0) | 2k | 58 % | 17 % |
| 2026-11-14 04:26 | codex | fix-realism [gpt-6.1-sol high] | 3.3 | 842k (790k) | 7k | 52.0 % | 74.0 % |
| 2026-11-14 04:27 | codex | blind [gpt-6-luna high] | 0.5 | 86k (71k) | 1k | 52.0 % | 74.0 % |
| 2026-11-14 04:28 | gemini | review 5 | 0.5 | 11k (0) | 8k | 78 % | 23 % |

**codex**: 4 sessions, 21 minutes, 4169k input (3943k cached), 40k output

**gemini**: 11 sessions, 5 minutes, 118k input (0 cached), 74k output

## Next

1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.
2. The owner: `./qf.sh load diversity_in_the_living_world_1_the_living_world --batch <name> --prefix ABCD` (a dry run), then `--commit`.
