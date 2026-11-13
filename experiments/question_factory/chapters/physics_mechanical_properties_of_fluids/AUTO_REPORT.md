# Automatic run: Mechanical Properties of Fluids

**NEEDS DECISION**: the reviewer's verdicts

- branch `codex/qf-physics_mechanical_properties_of_fluids-2026-11-13`, updated 2026-11-13 21:16
- 98 questions; blind solve agrees on 98; review: 97 ok, 1 fix, 0 drop
- questions per variant (sets): 2; fix rounds: 1; writing sessions: 0
- new figure tools waiting for Claude's review and promotion: none
- allowances at the start: Codex 5h 0% (resets Fri 13 Nov 21:27), week 40% (resets Mon 16 Nov 17:25); Gemini 5h 1% (resets Fri 13 Nov 21:22), week 1% (resets Fri 20 Nov 16:22)
- allowances now: Codex 5h 69% (resets Fri 13 Nov 21:27), week 51% (resets Mon 16 Nov 17:25); Gemini 5h 34% (resets Fri 13 Nov 21:22), week 10% (resets Fri 20 Nov 16:22)

## Disputed (Codex left these unchanged; Claude and the owner decide)

- **C2.1-s2**: reviewer: In wrong_options for option (4), interchanging the driving depth (2.4 m) and fall height (1.2 m) gives R = 2√(1.2 × 2.4) = 3.39 m (the same range) because R is symmetric in h and y. The distractor value 4.8 m actually comes from mistakenly using the depth (2.4 m) as both the efflux head and the fall height (R = 2 × 2.4 m = 4.8 m), or using R = 2h. Update the wrong_options explanation accordingly. — Codex: left unchanged without a reason

## Steps

| time | step | result |
|---|---|---|
| 2026-11-13 16:44 | review | Gemini reviewed 25 of 25: 25 ok, 0 fix, 0 drop |
| 2026-11-13 18:37 | blind | blind solve: 2 agree, 0 disagree, 0 not answered |
| 2026-11-13 18:37 | export | render + export: 2 figures drawn into chapters/physics_mechanical_properties_of_fluids/figs/ / 49 questions, 33 wordless solutions  , 0 figure requests / 47 rows keep their earlier 'ok'; 2 need review / patterns.csv, 49 solutions (1 do not build: [('C3.2', ['question.figure: no figure tool called "spin_in_flow" (see QXFigures.catalog(), or /notes/figures.html)'])]), fingerprints, REVIEW_PACK.md |
| 2026-11-13 18:37 | review | Gemini reviewed 2 of 2: 2 ok, 0 fix, 0 drop |
| 2026-11-13 20:56 | more | set 2, writing session 1: written and checked |
| 2026-11-13 21:00 | blind | blind solve: 49 agree, 0 disagree, 0 not answered |
| 2026-11-13 21:00 | export | render + export: 4 figures drawn into chapters/physics_mechanical_properties_of_fluids/figs/ / 98 questions, 66 wordless solutions  , 0 figure requests / 49 rows keep their earlier 'ok'; 49 need review / patterns.csv, 98 solutions (0 do not build), fingerprints, REVIEW_PACK.md |
| 2026-11-13 21:15 | review | Gemini reviewed 49 of 49: 48 ok, 1 fix, 0 drop |
| 2026-11-13 21:16 | fix-review | fix round 1 (the reviewer's verdicts): 1 questions; unchanged (disputed): ['C2.1-s2'] |

## Usage (every session)

| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |
|---|---|---|---|---|---|---|---|
| 2026-11-13 18:37 | codex | blind | 0.5 | 117k (102k) | 765 | 27.0 % | 44.0 % |
| 2026-11-13 18:37 | gemini | review 2 | 0.3 | 9k (0) | 4k | 6 % | 2 % |
| 2026-11-13 20:56 | codex | more-s2 | 13.2 | 2951k (2861k) | 32k | 61.0 % | 50.0 % |
| 2026-11-13 20:59 | codex | blind | 2.8 | 276k (245k) | 7k | 63.0 % | 50.0 % |
| 2026-11-13 21:01 | gemini | review 6 | 0.7 | 11k (0) | 12k | 21 % | 6 % |
| 2026-11-13 21:03 | gemini | review 6 | 1.1 | 12k (0) | 18k | 22 % | 6 % |
| 2026-11-13 21:03 | gemini | review 6 | 0.8 | 11k (0) | 14k | 22 % | 6 % |
| 2026-11-13 21:07 | gemini | review 6 | 3.3 | 15k (9k) | 57k | 27 % | 8 % |
| 2026-11-13 21:08 | gemini | review 6 | 0.9 | 15k (9k) | 13k | 28 % | 9 % |
| 2026-11-13 21:09 | gemini | review 6 | 1.0 | 12k (0) | 16k | 29 % | 9 % |
| 2026-11-13 21:10 | gemini | review 6 | 1.3 | 11k (0) | 22k | 31 % | 9 % |
| 2026-11-13 21:13 | gemini | review 6 | 3.3 | 12k (0) | 60k | 32 % | 9 % |
| 2026-11-13 21:15 | gemini | review 1 | 1.4 | 10k (0) | 17k | 34 % | 10 % |
| 2026-11-13 21:16 | codex | fix | 0.8 | 222k (207k) | 1k | 70.0 % | 51.0 % |

**codex**: 4 sessions, 17 minutes, 3566k input (3415k cached), 41k output

**gemini**: 10 sessions, 14 minutes, 119k input (19k cached), 232k output

## Next

1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.
2. The owner: `./qf.sh load physics_mechanical_properties_of_fluids --batch <name> --prefix ABCD` (a dry run), then `--commit`.
