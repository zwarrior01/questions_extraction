# Automatic run: 14: Breathing and Exchange of Gases

**STOPPED**: 3 fix rounds done and questions still need fixing

- branch `codex/qf-human_physiology_14_breathing_and_exchange_of_gases-2026-11-29`, updated 2026-11-30 04:03
- 120 questions; blind solve agrees on 120; review: 119 ok, 1 fix, 0 drop
- questions per variant (sets): 2; fix rounds: 3; writing sessions: 1
- new figure tools waiting for Claude's review and promotion: respiratory_identification
- allowances at the start: Codex 5h 18% (resets Mon 30 Nov 03:03), week 10% (resets Sun 06 Dec 08:21); Gemini 5h 1% (resets Mon 30 Nov 03:11), week 8% (resets Sat 05 Dec 18:00)
- allowances now: Codex 5h 64% (resets Mon 30 Nov 08:05), week 34% (resets Sun 06 Dec 08:21); Gemini 5h 64% (resets Mon 30 Nov 08:11), week 33% (resets Sat 05 Dec 18:00)

## Disputed (Codex left these unchanged; Claude and the owner decide)

- **E1.2-s2**: reviewer: Classic Assertion-Reason question with sound logic: Reason correctly states function but does not explain anatomical location. — Codex: The assertion and reason are both true, but the reason describes what the pneumotaxic centre does; it does not explain why the centre is anatomically located in the pons. The correct standard assertion–reason choice is “both true, but R is not the correct explanation of A” (option 2).

## Still marked fix or drop

- **A1.3-s2** [fix]: In the explanation, the second sentence is truncated: add the missing subject at the beginning ('Option 3 is incorrect because a thick impermeable covering impedes gas diffusion.').

## Steps

| time | step | result |
|---|---|---|
| 2026-11-29 22:47 | make | writing session 1: levels pass |
| 2026-11-29 22:50 | blind | blind solve: 60 agree, 0 disagree, 0 not answered |
| 2026-11-29 22:50 | export | render + export: 4 figures drawn into chapters/human_physiology_14_breathing_and_exchange_of_gases/figs/ / 60 questions, 10 wordless solutions  , 0 figure requests / patterns.csv, 60 solutions (2 do not build: [('A3.3', ['question.figure: no figure tool called "respiratory_identification" (see QXFigures.catalog(), or /notes/figures.html)']), ('C3.1', ['question.figure: no figure tool called "respiratory_identifica |
| 2026-11-29 22:59 | review | Gemini reviewed 60 of 60: 60 ok, 0 fix, 0 drop |
| 2026-11-29 23:40 | benchmark | benchmark: realism 3.45 average over 60; 8 at 2 or below |
| 2026-11-30 03:09 | fix-realism | realism round: 8 questions rewritten in exam style |
| 2026-11-30 03:10 | blind | blind solve: 8 agree, 0 disagree, 0 not answered |
| 2026-11-30 03:10 | export | render + export: 4 figures drawn into chapters/human_physiology_14_breathing_and_exchange_of_gases/figs/ / 60 questions, 8 wordless solutions  , 0 figure requests / 52 rows keep their earlier 'ok'; 8 need review / patterns.csv, 60 solutions (2 do not build: [('A3.3', ['question.figure: no figure tool called "respiratory_identification" (see QXFigures.catalog(), or /notes/figures.html)']), ('C3.1', ['question.figur |
| 2026-11-30 03:11 | review | Gemini reviewed 8 of 8: 8 ok, 0 fix, 0 drop |
| 2026-11-30 03:17 | benchmark | benchmark: realism 3.77 average over 60; 0 at 2 or below |
| 2026-11-30 03:40 | more | set 2, writing session 1: written and checked (+60 questions) |
| 2026-11-30 03:43 | blind | blind solve: 57 agree, 3 disagree, 0 not answered |
| 2026-11-30 03:45 | fix-blind | fix round 1 (the blind solve disagreed): 3 questions; unchanged (disputed): ['E1.2-s2'] |
| 2026-11-30 03:46 | blind | blind solve: 3 agree, 0 disagree, 0 not answered |
| 2026-11-30 03:46 | export | render + export: 8 figures drawn into chapters/human_physiology_14_breathing_and_exchange_of_gases/figs/ / 120 questions, 18 wordless solutions  , 0 figure requests / 60 rows keep their earlier 'ok'; 60 need review / patterns.csv, 120 solutions (4 do not build: [('A3.3', ['question.figure: no figure tool called "respiratory_identification" (see QXFigures.catalog(), or /notes/figures.html)']), ('C3.1', ['question.f |
| 2026-11-30 03:57 | review | Gemini reviewed 60 of 60: 57 ok, 3 fix, 0 drop |
| 2026-11-30 03:58 | fix-review | fix round 2 (the reviewer's verdicts): 3 questions; unchanged (disputed): [] |
| 2026-11-30 03:59 | blind | blind solve: 2 agree, 0 disagree, 0 not answered |
| 2026-11-30 03:59 | export | render + export: 8 figures drawn into chapters/human_physiology_14_breathing_and_exchange_of_gases/figs/ / 120 questions, 18 wordless solutions  , 0 figure requests / 117 rows keep their earlier 'ok'; 3 need review / patterns.csv, 120 solutions (4 do not build: [('A3.3', ['question.figure: no figure tool called "respiratory_identification" (see QXFigures.catalog(), or /notes/figures.html)']), ('C3.1', ['question.f |
| 2026-11-30 04:00 | review | Gemini reviewed 3 of 3: 1 ok, 2 fix, 0 drop |
| 2026-11-30 04:01 | fix-review | fix round 3 (the reviewer's verdicts): 2 questions; unchanged (disputed): [] |
| 2026-11-30 04:02 | blind | blind solve: 1 agree, 0 disagree, 0 not answered |
| 2026-11-30 04:02 | export | render + export: 8 figures drawn into chapters/human_physiology_14_breathing_and_exchange_of_gases/figs/ / 120 questions, 18 wordless solutions  , 0 figure requests / 118 rows keep their earlier 'ok'; 2 need review / patterns.csv, 120 solutions (4 do not build: [('A3.3', ['question.figure: no figure tool called "respiratory_identification" (see QXFigures.catalog(), or /notes/figures.html)']), ('C3.1', ['question.f |
| 2026-11-30 04:03 | review | Gemini reviewed 2 of 2: 1 ok, 1 fix, 0 drop |

## Usage (every session)

| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |
|---|---|---|---|---|---|---|---|
| 2026-11-29 22:47 | codex | make [gpt-6.1-sol high] | 17.2 | 5590k (5437k) | 43k | 65.0 % | 18.0 % |
| 2026-11-29 22:50 | codex | blind [gpt-6-luna high] | 2.5 | 304k (268k) | 7k | 73.0 % | 19.0 % |
| 2026-11-29 22:51 | gemini | review 6 | 0.7 | 11k (0) | 10k | 1 % | 8 % |
| 2026-11-29 22:52 | gemini | review 6 | 0.7 | 16k (9k) | 8k | 2 % | 8 % |
| 2026-11-29 22:53 | gemini | review 6 | 0.8 | 15k (9k) | 9k | 1 % | 8 % |
| 2026-11-29 22:53 | gemini | review 6 | 0.5 | 12k (0) | 7k | 2 % | 8 % |
| 2026-11-29 22:54 | gemini | review 6 | 0.6 | 12k (0) | 9k | 2 % | 8 % |
| 2026-11-29 22:55 | gemini | review 6 | 0.9 | 16k (9k) | 13k | 3 % | 8 % |
| 2026-11-29 22:56 | gemini | review 6 | 1.4 | 14k (11k) | 20k | 3 % | 8 % |
| 2026-11-29 22:57 | gemini | review 6 | 0.5 | 12k (0) | 7k | 3 % | 8 % |
| 2026-11-29 22:57 | gemini | review 6 | 0.6 | 12k (0) | 8k | 3 % | 8 % |
| 2026-11-29 22:59 | gemini | review 6 | 1.5 | 11k (0) | 7k | 4 % | 9 % |
| 2026-11-29 23:00 | gemini | coverage [gemini-3.8-flash-low] | 1.1 | 0 (0) | 0 | 5 % | 9 % |
| 2026-11-29 23:40 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 39.7 | 0 (0) | 0 | 38 % | 17 % |
| 2026-11-30 03:09 | codex | fix-realism [gpt-6.1-sol high] | 3.6 | 888k (828k) | 8k | 27.0 % | 28.0 % |
| 2026-11-30 03:10 | codex | blind [gpt-6-luna high] | 0.8 | 119k (95k) | 2k | 30.0 % | 28.0 % |
| 2026-11-30 03:11 | gemini | review 6 | 0.8 | 12k (0) | 10k | 38 % | 16 % |
| 2026-11-30 03:11 | gemini | review 2 | 0.3 | 10k (0) | 3k | 0 % | 16 % |
| 2026-11-30 03:17 | gemini | benchmark [gemini-3.8-flash-high / gemini-3.8-flash-medium] | 5.3 | 0 (0) | 0 | 3 % | 18 % |
| 2026-11-30 03:40 | codex | more-s2 [gpt-6-luna high] | 23.3 | 3290k (3196k) | 25k | 46.0 % | 31.0 % |
| 2026-11-30 03:43 | codex | blind [gpt-6-luna high] | 2.1 | 221k (187k) | 6k | 49.0 % | 31.0 % |
| 2026-11-30 03:45 | codex | fix [gpt-6-luna medium] | 2.1 | 479k (425k) | 5k | 52.0 % | 32.0 % |
| 2026-11-30 03:46 | codex | blind [gpt-6-luna high] | 0.8 | 172k (155k) | 2k | 52.0 % | 32.0 % |
| 2026-11-30 03:48 | gemini | review 6 | 1.4 | 11k (0) | 19k | 52 % | 30 % |
| 2026-11-30 03:50 | gemini | review 6 | 1.8 | 15k (9k) | 23k | 54 % | 30 % |
| 2026-11-30 03:51 | gemini | review 6 | 1.3 | 24k (50k) | 15k | 56 % | 31 % |
| 2026-11-30 03:52 | gemini | review 6 | 0.5 | 12k (0) | 6k | 57 % | 31 % |
| 2026-11-30 03:52 | gemini | review 6 | 0.6 | 12k (0) | 8k | 58 % | 31 % |
| 2026-11-30 03:53 | gemini | review 6 | 0.7 | 14k (12k) | 11k | 59 % | 31 % |
| 2026-11-30 03:54 | gemini | review 6 | 0.7 | 14k (11k) | 7k | 60 % | 32 % |
| 2026-11-30 03:54 | gemini | review 6 | 0.5 | 11k (0) | 7k | 60 % | 32 % |
| 2026-11-30 03:55 | gemini | review 6 | 0.6 | 11k (0) | 7k | 61 % | 32 % |
| 2026-11-30 03:57 | gemini | review 6 | 1.8 | 11k (0) | 9k | 62 % | 32 % |
| 2026-11-30 03:58 | codex | fix [gpt-6-luna medium] | 1.0 | 202k (177k) | 2k | 53.0 % | 32.0 % |
| 2026-11-30 03:59 | codex | blind [gpt-6-luna high] | 0.4 | 88k (59k) | 685 | 56.0 % | 32.0 % |
| 2026-11-30 04:00 | gemini | review 3 | 1.1 | 11k (0) | 14k | 63 % | 33 % |
| 2026-11-30 04:01 | codex | fix [gpt-6.1-sol medium] | 1.0 | 187k (170k) | 2k | 61.0 % | 33.0 % |
| 2026-11-30 04:02 | codex | blind [gpt-6-luna high] | 0.3 | 88k (73k) | 384 | 62.0 % | 33.0 % |
| 2026-11-30 04:03 | gemini | review 2 | 0.5 | 10k (0) | 5k | 63 % | 33 % |

**codex**: 12 sessions, 55 minutes, 11628k input (11068k cached), 104k output

**gemini**: 27 sessions, 67 minutes, 309k input (121k cached), 243k output

## Next

1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.
2. The owner: `./qf.sh load human_physiology_14_breathing_and_exchange_of_gases --batch <name> --prefix ABCD` (a dry run), then `--commit`.
