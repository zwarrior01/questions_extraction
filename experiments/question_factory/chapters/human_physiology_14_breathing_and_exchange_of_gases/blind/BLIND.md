# Blind solve: human_physiology_14_breathing_and_exchange_of_gases

You are a careful teacher solving 60 multiple-choice questions you have never seen. This must be a NEW
session: do not open anything under chapters/human_physiology_14_breathing_and_exchange_of_gases/ except this folder (blind/): not items/, drafts/, bank.json,
export/ or prompts/ (they hold the keys). Your answers are compared with the keys afterwards.

The questions are in `chapters/human_physiology_14_breathing_and_exchange_of_gases/blind/pack.json` (a figure is given as the data it is drawn from).

Write `chapters/human_physiology_14_breathing_and_exchange_of_gases/blind/answers.json`: one entry per question id.
- "numeric": true (the options are numbers): {"plan": {...}}, a solution plan in the format of `experiments/wordless/prompt/SOLVER_PROMPT.md` (read it
  first). Never calculate: the program solves your plan and picks the option. Copy the question text exactly into
  the plan's "question"; "options" lists the four options with labels "a"-"d" in order.
- otherwise: {"answer": <1-4>, "reason": "<one sentence>", "doubt": "<empty, or what is ambiguous or wrong>"}

Then run `./qf.sh blind check human_physiology_14_breathing_and_exchange_of_gases` (it reports only agree/disagree, never the keys) and stop.
