# Task for Codex, round 3 (Solutions, wording of the rebuilt examples only)

Branch: continue `codex/rework-chem12-solutions`. Read `04_review.md` and `LESSONS.md` (lessons 8-11). Edit only the builders
in `experiments/notes_gen/claude_notes/chem12_ch1/` (mainly `examples.py`), rebuild with `run.py`, rerun `check_chapter.py --fix`.

1. Remove every "Using $n$, ..." line. Each calculation line is the book's own line, written once, then its picture.
2. Write the book's rounded value in the line (5.83 x 10^-6, 0.322, 0.2134), never an ellipsis; the picture may show more digits.
3. When a picture divides after scaling by a power of ten, say it in the line once ("multiply top and bottom by 100 so the
   divisor is a whole number"), or divide the book's numbers directly if the tool allows.
4. The line that computes a value comes before the line that states the final answer.
5. Keep all 15 examples, the 66 pictures' in/out links, and everything else unchanged. No figure, shared code or DB changes.
6. Report: `06_report.md`, commit hash on line 1, checker output verbatim, and a before/after of two examples.
Stop after this round.
