# Automatic run: Mechanical Properties of Solids

**READY**

- branch `codex/qf-physics_mechanical_properties_of_solids-2026-11-13`, updated 2026-11-13 18:36
- 49 questions; blind solve agrees on 49; review: 49 ok, 0 fix, 0 drop
- fix rounds: 0; writing sessions: 1
- new figure tools waiting for Claude's review and promotion: none
- allowances at the start: Codex 5h 0% (resets Fri 13 Nov 21:27), week 40% (resets Mon 16 Nov 17:25); Gemini 5h 2% (resets Fri 13 Nov 21:22), week 1% (resets Fri 20 Nov 16:22)
- allowances now: Codex 5h 27% (resets Fri 13 Nov 21:27), week 44% (resets Mon 16 Nov 17:25); Gemini 5h 6% (resets Fri 13 Nov 21:22), week 2% (resets Fri 20 Nov 16:22)

## Steps

| time | step | result |
|---|---|---|
| 2026-11-13 17:32 | make | writing session 1: levels pass |
| 2026-11-13 17:36 | blind | blind solve: 49 agree, 0 disagree, 0 not answered |
| 2026-11-13 17:36 | export | render + export: 12 figures drawn into chapters/physics_mechanical_properties_of_solids/figs/ / 49 questions, 35 wordless solutions  , 0 figure requests / patterns.csv, 49 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-13 17:47 | review | Gemini reviewed 49 of 49: 49 ok, 0 fix, 0 drop |
| 2026-11-13 18:35 | blind | blind solve: 1 agree, 0 disagree, 0 not answered |
| 2026-11-13 18:35 | export | render + export: 12 figures drawn into chapters/physics_mechanical_properties_of_solids/figs/ / 49 questions, 35 wordless solutions  , 0 figure requests / 48 rows keep their earlier 'ok'; 1 need review / patterns.csv, 49 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-13 18:36 | review | Gemini reviewed 1 of 1: 1 ok, 0 fix, 0 drop |

## Usage (every session)

| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |
|---|---|---|---|---|---|---|---|
| 2026-11-13 17:32 | codex | make | 24.6 | 8911k (8695k) | 51k | 24.0 % | 44.0 % |
| 2026-11-13 17:36 | codex | blind | 4.0 | 323k (295k) | 8k | 26.0 % | 44.0 % |
| 2026-11-13 17:37 | gemini | review 6 | 0.7 | 11k (0) | 11k | 5 % | 2 % |
| 2026-11-13 17:38 | gemini | review 6 | 1.0 | 15k (9k) | 16k | 4 % | 1 % |
| 2026-11-13 17:40 | gemini | review 6 | 1.6 | 18k (11k) | 28k | 5 % | 1 % |
| 2026-11-13 17:43 | gemini | review 6 | 3.1 | 15k (11k) | 52k | 5 % | 2 % |
| 2026-11-13 17:44 | gemini | review 6 | 1.3 | 14k (11k) | 22k | 5 % | 2 % |
| 2026-11-13 17:45 | gemini | review 6 | 0.6 | 11k (0) | 10k | 6 % | 2 % |
| 2026-11-13 17:46 | gemini | review 6 | 0.8 | 11k (0) | 15k | 6 % | 2 % |
| 2026-11-13 17:47 | gemini | review 6 | 1.0 | 14k (9k) | 16k | 6 % | 2 % |
| 2026-11-13 17:47 | gemini | review 1 | 0.3 | 9k (0) | 3k | 6 % | 2 % |
| 2026-11-13 18:35 | codex | blind | 0.5 | 116k (101k) | 547 | 27.0 % | 44.0 % |
| 2026-11-13 18:36 | gemini | review 1 | 0.4 | 9k (0) | 4k | 6 % | 2 % |

**codex**: 3 sessions, 29 minutes, 9350k input (9091k cached), 59k output

**gemini**: 10 sessions, 11 minutes, 127k input (51k cached), 177k output

## Next

1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.
2. The owner: `./qf.sh load physics_mechanical_properties_of_solids --batch <name> --prefix ABCD` (a dry run), then `--commit`.
