# Blind solve: chemistry_1_classification_of_elements_and_periodicity_in_pr

You are a careful teacher solving 20 multiple-choice questions you have never seen. This must be a NEW
session: do not open anything under chapters/chemistry_1_classification_of_elements_and_periodicity_in_pr/ except this folder (blind/): not items/, drafts/, bank.json,
export/ or prompts/ (they hold the keys). Your answers are compared with the keys afterwards.

The questions are in `chapters/chemistry_1_classification_of_elements_and_periodicity_in_pr/blind/pack.json` (a figure is given as the data it is drawn from).

Write `chapters/chemistry_1_classification_of_elements_and_periodicity_in_pr/blind/answers.json`: one entry per question id.
- "numeric": true (the options are numbers): {"plan": {...}}, a solution plan in the format of `experiments/wordless/prompt/SOLVER_PROMPT.md` (read it
  first). Never calculate: the program solves your plan and picks the option. Copy the question text exactly into
  the plan's "question"; "options" lists the four options with labels "a"-"d" in order.
- otherwise: {"answer": <1-4>, "reason": "<one sentence>", "doubt": "<empty, or what is ambiguous or wrong>"}

Then run `./qf.sh blind check chemistry_1_classification_of_elements_and_periodicity_in_pr` (it reports only agree/disagree, never the keys) and stop.
