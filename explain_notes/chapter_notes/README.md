# Chapter notes (phone-first pages for the app): record and decisions

## Status (2026-11-20, night)
| Chapter | Pages | Status | How made |
|---|---|---|---|
| Mechanical Properties of Solids | `phy11-solids/` 01–06 | **Final, passes all checks** | Codex Sol built the best of 4 makers from the judge's per-section spec. It fixed all 24 errors the judge found and added tables, flowcharts and Exemplar boxes. |
| System of Particles and Rotational Motion | `phy11-rotation/` 01–09 | **Fixed, passes all checks and the Codex release check** | Astra teaching guide → ChatGPT pages → Codex review (21 text and 17 picture problems) → Codex fixes; pictures are now generated from shared coordinates (`tools/`). The last blocker ("uniform body" condition) was fixed by Claude. Exemplar boxes are titled "Practice (Exemplar style)": the book numbers could not be verified. |

## Question bank issues found by the release check (need the owner's OK to change the database)
The release check (`judging/release_check_2026-11-21.md`) found these in the Solids questions, not in the notes:
- **Graph missing from the question:** QSOB_Q057, QSOB_Q058, QSOB_Q059, QSOL_Q021, QSOL_Q022 (8.4); QSOB_Q064, QSOL_Q026 (8.5).
- **Missing condition:**
  - QSOB_Q060: add "assume linear up to the elastic limit".
  - QSOB_Q097: add "obeys Hooke's law throughout".
- **Minor:**
  - QSOB_Q107: ask for the magnitude.
  - QSOB_Q078: say "for a positive-ν material".

## The pilot (Solids, 4 makers, the same brief)
- Scores out of 5, from Codex's student-side judging:
  - Codex Sol alone: 4.58
  - ChatGPT alone: 4.48 (it had read Sol's pages first, so it is not independent)
  - Astra guide → ChatGPT: 4.42
  - Our current notes: 3.04
- Details: `judging/judge_codex.md`, `judging/judge_claude.md`, `judging/RUBRIC.md`, `judging/stats.csv`.
- **What helps students most:**
  - a deciding question before each formula;
  - doubt boxes in the student's own words;
  - one experiment carried through several representations;
  - worked examples laddered up to the hardest question type;
  - tall pictures drawn from the real numbers;
  - a short core route with JEE methods folded away nearby.
- **Our current notes** miss whole question families (adiabatic vs isothermal bulk modulus; a spring stretching = shear; stored energy → kinetic energy). They also carry 14 text issues.

## The method from now on
1. Codex Astra writes a teaching guide per page.
2. ChatGPT writes the pages from the guide and `BRIEF_CHAPTER.md`:
   - required: comparison tables, flowcharts, NCERT Exemplar problems solved under their sections, doubt boxes, a core route plus JEE method boxes, pictures drawn from the numbers.
3. The autopilot checks every page:
   - phone width, label overlap and size, fonts, dark mode;
   - the required parts;
   - no combining-arrow vectors;
   - a Gemini fact review.
4. Codex reviews the finished chapter for correctness, including every picture, and Claude looks at every page.
5. Fix, then re-check, before students see it.

## Things to know
- **Exemplar numbers are from memory** (no access to the book). The review flags doubtful ones; uncertain ones get retitled "Practice (Exemplar style)".
- **Script checks and Gemini do not catch wrong physics in pictures** (a non-perpendicular lever arm, a wrong force direction). The Codex review does. Never skip it.
- **ChatGPT reads other makers' files if they are on the branch.** Keep comparison runs separate.
- **ChatGPT's GitHub tool can drop mid-run** (it happened at page 9 of Chapter 6).
- **Usage:**
  - ChatGPT: 36 of 40 messages.
  - Codex this evening: from 67% to 82% of the week; the 5-hour window reached 96%.

Full row-by-row record: `RECORD.csv`.
