# Automatic run: Mechanical Properties of Fluids

**READY**

- branch `codex/qf-physics_mechanical_properties_of_fluids-2026-11-13`, updated 2026-11-13 18:38
- 49 questions; blind solve agrees on 49; review: 49 ok, 0 fix, 0 drop
- fix rounds: 0; writing sessions: 0
- new figure tools waiting for Claude's review and promotion: spin_in_flow
- allowances at the start: Codex 5h 0% (resets Fri 13 Nov 21:27), week 40% (resets Mon 16 Nov 17:25); Gemini 5h 1% (resets Fri 13 Nov 21:22), week 1% (resets Fri 20 Nov 16:22)
- allowances now: Codex 5h 27% (resets Fri 13 Nov 21:27), week 44% (resets Mon 16 Nov 17:25); Gemini 5h 6% (resets Fri 13 Nov 21:22), week 2% (resets Fri 20 Nov 16:22)

## Steps

| time | step | result |
|---|---|---|
| 2026-11-13 16:44 | review | Gemini reviewed 25 of 25: 25 ok, 0 fix, 0 drop |
| 2026-11-13 18:37 | blind | blind solve: 2 agree, 0 disagree, 0 not answered |
| 2026-11-13 18:37 | export | render + export: 2 figures drawn into chapters/physics_mechanical_properties_of_fluids/figs/ / 49 questions, 33 wordless solutions  , 0 figure requests / 47 rows keep their earlier 'ok'; 2 need review / patterns.csv, 49 solutions (1 do not build: [('C3.2', ['question.figure: no figure tool called "spin_in_flow" (see QXFigures.catalog(), or /notes/figures.html)'])]), fingerprints, REVIEW_PACK.md |
| 2026-11-13 18:37 | review | Gemini reviewed 2 of 2: 2 ok, 0 fix, 0 drop |

## Usage (every session)

| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |
|---|---|---|---|---|---|---|---|
| 2026-11-13 18:37 | codex | blind | 0.5 | 117k (102k) | 765 | 27.0 % | 44.0 % |
| 2026-11-13 18:37 | gemini | review 2 | 0.3 | 9k (0) | 4k | 6 % | 2 % |

**codex**: 1 sessions, 0 minutes, 117k input (102k cached), 765 output

**gemini**: 1 sessions, 0 minutes, 9k input (0 cached), 4k output

## Next

1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.
2. The owner: `./qf.sh load physics_mechanical_properties_of_fluids --batch <name> --prefix ABCD` (a dry run), then `--commit`.
