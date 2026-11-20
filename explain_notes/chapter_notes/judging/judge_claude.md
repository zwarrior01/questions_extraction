# Notes pilot (Mechanical Properties of Solids): Claude's own judgment, 2026-11-20

Written separately from Codex's judge (judge_codex.md). It is based on:
- phone screenshots (390 px) of every page;
- the page stats;
- a question-type coverage test on section 8.5;
- the automatic checks (phone width, label overlap and clipping, fonts, dark mode, size);
- spot recomputation of worked examples.

## Ranking from a student's side
1. **Guided (Astra guide → ChatGPT), as a first read.**
   - Strengths:
     - It is the shortest: 5.4k words over the 6 pages.
     - It has the most pictures.
     - Explicit "Doubt:" boxes in the student's own words.
     - Numbered worked examples.
     - A "one route through the section" summary.
     - It still covers the JEE twists in 8.5.
   - Weakest point: its graphs. There are loading/unloading loops that create energy, a wrong curvature on the gas curve, an unloading line not parallel to OA, and overlapping labels.
2. **Sol (Codex alone), as the reference for strong students.**
   - Strength: the most complete multi-step JEE methods. It is the best for Ravi.
   - Weaknesses:
     - 8.5 is 30,600 px tall (36 phone screens). That is too long as a compulsory first read.
     - It has fewer pictures.
     - One picture is wrong: the "normal" is not perpendicular after scaling.
3. **ChatGPT alone.**
   - Strengths: clear and correct; no physics errors found.
   - Weakness: early pictures are tiny (8 px labels) and some labels are cut off.
   - It is NOT independent: it reused Sol's examples (72 N on 1.2 mm²; the 0.30 × 0.20 × 0.050 m block), because Sol's pages were on the branch when it started. Its result is "ChatGPT after reading Sol".
4. **Our current notes.**
   - Strengths: animated figures, sliders, concept links and "check yourself" are real strengths.
   - Weaknesses:
     - The handwriting font, heavy controls and very long pages (8.5 is 28,500 px) hurt on a phone.
     - They miss whole question families the bank tests: adiabatic vs isothermal bulk modulus, a spring stretching = shear of its wire, stored energy → KE of a slider.
     - Codex found 14 text issues (e.g. "G ≈ Y/3" as a rule; "more elastic = stretches less for the same load").

## What actually helps a student (seen across all four)
- A deciding question before the formula: which face, what is held equal, what stays after unloading.
- The wrong idea placed next to the evidence that dissolves it (doubt boxes).
- One experiment carried through several representations (marks → strain → graph point → slope → energy).
- Worked examples that ladder from easy to the bank's hardest family, using fresh numbers.
- Pictures that are tall, single-column and plotted from real numbers. A wrong picture teaches a false model.
- A short core route for the first read, with long JEE methods collapsible on the same page.
- Missing in all three new makers, as you noticed:
  - few comparison tables;
  - no flowcharts;
  - no solved NCERT Exemplar problems.
  These are now required in the chapter brief.

## Decision
- **Method for every chapter from now on:**
  1. A Codex Astra teaching guide.
  2. ChatGPT writes the pages from the guide plus the chapter brief: tables, flowcharts, Exemplar problems solved under their sections, a core route plus JEE method boxes, pictures from data.
  3. The autopilot checks every page: phone width, labels, fonts, dark mode, required parts, Gemini fact review.
  4. Codex judges the finished chapter against the question bank. Claude looks at every page.
- Keep each maker's pages as separate files; never overwrite another maker's folder.
- **Solids final notes:** Codex Sol builds them from the judge's per-section spec, taking the best of all four and fixing E01–E24 → chapter_notes/phy11-solids/.
- **Chapter 6 (System of Particles and Rotational Motion):** made with the method above → chapter_notes/phy11-rotation/.
