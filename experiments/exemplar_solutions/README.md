# Exemplar solutions: GPT writes, Luna arranges, the code checks

Chapter by chapter in the book's order. First: Physics Class 11, Units and Measurement (`units_and_measurement`, questions 2.1 to 2.44).

| Phase | Who | In | Out |
|---|---|---|---|
| 1. Solution procedure | GPT (ChatGPT, pushes to git) | `questions/<chapter>.json` + `GPT_TASK.md` | `procedures/<chapter>/<number>.md` |
| 2. Arrange into a page | Luna (`gpt-5.6-luna`, API) | the procedure + `LUNA_RULES.md` + studio SPEC, examples, tool catalog | `specs/<chapter>/<number>.json` + `report.json` |
| 3. Check | code | | every line, the answer, tool params, KaTeX; Luna's answer = GPT's answer |
| 4. Review | owner (phone) | a published page of the chapter | approve / fix |

## Commands (from the repository root)
```
node experiments/exemplar_solutions/check_procedures.js units_and_measurement          # phase 1 check: format, MCQ letters, every working line
python experiments/exemplar_solutions/luna_arrange.py units_and_measurement 2.1 2.32   # phase 2 for some questions (or none named: all new ones)
python experiments/exemplar_solutions/luna_arrange.py units_and_measurement --dry      # write the prompt only, no model call
python experiments/exemplar_solutions/luna_arrange.py --list-models                    # model names the key can use
node experiments/exemplar_solutions/check_specs.js units_and_measurement               # phase 3 again, any time
python3 experiments/solution_studio/bundle.py OUT --specs experiments/exemplar_solutions/specs/units_and_measurement   # pages to review
```
Use the project venv for Python (`.venv/bin/python`). The OpenAI key is read from the main checkout's `.env`.

## Notes
- `procedures/units_and_measurement/2.1.md`, `2.21.md`, `2.32.md` were written by Claude as the format examples GPT copies.
- There is no answer key. The checks prove the arithmetic and that Luna kept GPT's answer; they cannot prove GPT chose the right physics. That is what the review is for.
- Nothing here writes to the database.
- Not yet: dimensions such as `[M L T^-2]` are drawn but not checked (the line check treats them as words).
