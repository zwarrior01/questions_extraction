# Units and Measurement — all 44 exemplar questions

Open `index.html` in a browser. It is one self-contained, offline HTML file:
inline CSS, JavaScript, SVG and question data, with no CDN, fonts, imports or
network calls. No deployment was performed. The exemplar's original 2.1–2.44
numbering is preserved under the requested Class 11 Chapter 1 title.

## Source and fidelity

Source repository: `zwarrior01/questions_extraction`, branch
`claude/solution-studio`, under `experiments/exemplar_solutions/`.
`source.json` retains the entire question JSON and all 44 stored procedures.
`questions.json` includes original question text, readable display text,
source/base commit hashes, explanations, motion data, answers, disagreements and
source caveats. Long mathematical question displays are normalized or paraphrased
without dropping any subpart. Original text is retained for comparison.

The delivery branch is `gpt/exemplar-ch1-full-page`, created from `origin/main`.
All changes are contained in this directory. Existing figure, solution-player,
math and animation pipelines were not read or reused.

## Reading

Use the top jump menu or question list. Scroll slowly to reveal calculations.
Operands move from their preceding positions, merge into results, or split when
a power is expanded. Cancellation strokes and rolling digits show transformations.
Scrolling upward reverses them. Use **Show all working** for a static view.
System reduced-motion preference automatically shows all working. Light/dark
controls are in the header. Without JavaScript, all questions and working remain
readable; figures require JavaScript.

## Rebuild and verify

From this directory:

```sh
python3 author.py
python3 build.py
python3 check.py
node browser_test.cjs
```

Python uses only the standard library. Browser QA requires Playwright and a
Chromium executable; set `CHROMIUM_PATH` if it is not `/usr/bin/chromium`.
These are development dependencies only. The QA script starts and stops its own
loopback server. This environment's Chromium blocks `file:` navigation, so the
test uses HTTP; the delivered page itself has no server dependency.

`check.py` evaluates each arithmetic row with exact fractions, independently
checks recorded operations and half-even rounding with Decimal, validates
lineage references, verifies the precise mass-energy coefficient and square-root
approximation, and verifies key dimensional combinations. The pi approximation
is independently checked using Decimal Machin's formula. Symbolic derivations
still require human physics review; the script is not a general proof system.

## Browser evidence

`qa/browser-report.json` records the full 390×844 run, all 44 questions scrolled
in order, every transition exercised forward/backward, endpoint measurements,
console and network checks, reduced motion, 320/768 px checks and static fallback.
`qa/` also contains light/dark and representative question screenshots.

## Disagreements and assumptions

- **2.31:** procedure metadata says Reynolds number while its final answer says
  π. The page follows π and explicitly explains why a variable Reynolds number
  is a less suitable example of a constant.
- **2.5:** assumes 0.1 cm uncertainty on each side, as the procedure does.
- **2.13:** uses the procedure's interpretation of v as speed, not frequency ν.
- **2.23:** identifies the extracted q as θ.
- **2.25:** part (c) relies on the near equality of solar and lunar angular sizes.
- **2.33:** uses the small-area solid-angle approximation.
- **2.35:** distinguishes repeatability from independently known accuracy.
- **2.43:** explicitly supplies the procedure's external Sun/Earth ratio 109.
- **2.44:** shows 939.375 MeV from the printed coarse constants and 931.5 MeV
  from the procedure's precise constants; does not silently substitute them.

## Review priorities / limitations

Review the dense symbolic motion in 2.40 and the long exact fractions in 2.43–2.44.
Arithmetic lineage is operation-specific; symbolic lineage uses groups of terms.
Some figures are deliberately schematic and labelled accordingly. This is a long
chapter page, not a compact revision sheet. Tests use Chromium, not real-device
Safari. No audio explanation or interactive answer grading is included.

Tool contracts, usage and one-off limitations are documented in `TOOLS.md`.
