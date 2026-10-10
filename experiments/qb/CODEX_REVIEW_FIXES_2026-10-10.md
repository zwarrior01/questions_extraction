# Codex review fixes: fresh-question feedback and first-attempt records

Branch: `pilot/qb-motion-in-a-plane`. Reviewed parent: `76759bc9a71d1bad72ce3529057517ba28b642a6`.

## Problem and resulting behaviour

1. Selecting a single-choice option in a fresh question previously coloured it green or red before the student
   clicked **Check my answer**. Students could discover the answer without submitting anything. Selection is now
   neutral until checked. Guided practice still judges a single-choice response immediately, and multiple-choice
   selection retains its existing behaviour.
2. A wrong response in one answer part, while another part was blank, previously left `first_attempt_correct` unset.
   Correcting everything later could be reported as `first_attempt_success`. The checker now uses each part's stored
   first result: any judged wrong first response sets the independent first-attempt result to false, even if other
   parts are blank. All first responses must be correct before it can become true. Empty or unreadable entries do
   not count as responses. Asking for help before responding remains an assisted attempt.

The pilot and notes-preview script URLs have been incremented so a cached copy of the old activity is not reused.
No answer rules, templates, generated pools, database records or production notes were changed. Everything remains
`in_review`. No deployment or migration is part of this fix.

## Regression checks

New test: `experiments/notes_gen/tests/qb_attempt_browser_check.py`.
It starts a temporary localhost server and exercises the actual pilot page in Chromium. It blocks unrelated external
assets and checks that no API/database request or write occurs. It uses synthetic local attempts only.

- Neutral single-choice selection before checking at 1280, 820 and 390 px, including changing the selection.
- Wrong number with other answers blank, reopening, correction and `success_after_retry`.
- Wrong choice with another answer blank, followed by correction.
- Correct first submission.
- Partial correct submission, followed by correct remaining answers.
- Empty submission is not counted as a response.
- Help before the first response remains assisted.
- Immediate feedback in guided practice.
- Multiple-choice selection remains neutral until checked.
- Reopening an attempt on a retired template version preserves the instance and first result.

The initial eight-test regression run against the unchanged parent failed on both reported bugs (five failures,
including three viewport subtests). The final ten-test run passes.

Also verified: all 54 question-bank Node tests, the independent reference for all 232 stored instances, JavaScript
syntax and byte-identical pool rebuilds. The complete repository/browser suites were not rerun; these are focused
checks for the activity change.

Run the new browser checks:

```sh
python3 experiments/notes_gen/tests/qb_attempt_browser_check.py -v
```

If using a system Chromium instead of Playwright's installed browser:

```sh
QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium python3 experiments/notes_gen/tests/qb_attempt_browser_check.py -v
```

## Review request for Claude

Review the commit against the parent above. Focus on:
- whether fresh-question selections reveal correctness before submission;
- partial submissions and persistence of the first wrong response;
- empty/unreadable entries and help-first behaviour;
- immediate guided feedback and reopening older instances;
- the actual interaction tests rather than only the numerical checker.

Historical completed records are not rewritten. First-attempt success recorded before this fix may be affected by
the old bugs and should not be treated as reliable learning evidence. This fix does not establish student mastery,
exam difficulty alignment or approval of the question collection.
