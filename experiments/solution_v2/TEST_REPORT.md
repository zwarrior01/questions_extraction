# Solution v2 verification

Entry point: `frontend/solution_v2/index.html`. Keep the repository structure so all relative script and stylesheet paths resolve. The checked-in data bundle needs no build or service. The browser suite serves the repository over loopback because this managed Chromium blocks `file://` navigation.

## Commands and results

Run from the repository root:

```text
$ node experiments/solution_v2/tests/check.js
v2 content/tools: 582 checks pass; 10 samples; 75 scenes; 63 routing entries.

$ python3 experiments/solution_v2/tests/physics.py
Physics / migration: 46 checks pass. Sight angle = 23.2029118038° (g = 9.8).

$ python3 experiments/solution_v2/tests/browser.py
Browser: 2106 checks pass; 675 scene frames; widths 320/400/1000; no errors or outside requests. File navigation: blocked by managed Chromium policy.
```

Python physics checks require SymPy. Browser checks require Python Playwright and Chromium; `CHROMIUM_PATH` may override `/usr/bin/chromium`. These are development verification dependencies, not page dependencies. JavaScript syntax was also checked with Node.

The Node checks load the existing local figure packs and the two additions. They validate each authored maths tool, render sample diagrams/maths at three times, reject nonfinite SVG output, verify quantity references and the Given → Find order, and check the ten-sample/63-question counts.

The independent SymPy calculations cover the dot product, range ratio, speed conversion, exact bombing time/run and approximate sight angle, rain velocity, four matching angles, incline range and optimum, and runner components/time/range. Converter checks preserve each complete original spec and the explicit review gate. These checks validate the stated sample physics; they do not certify a general symbolic solver.

The browser suite covers all 75 scenes at 0%, 50% and 100% at each of 320, 400 and 1000 px: 675 frames. It checks body width, successful diagram rendering, absence of tool errors and each final Answer scene. Additional checks cover both link directions, deterministic rewind, play/pause, reduced motion, keyboard scrubbing, example navigation, source questions, final maths in the ledger and a 400 px Verdana/20 px text stress case. Browser console errors and outside requests were both empty. Machine-readable results are in `tests/artifacts/browser.json`.

## Visual review

I inspected local Chromium screenshots at 400 px, including these scenes at completed progress (indices below are zero-based, matching the test fixture):

| Sample | Scenes inspected |
|---|---|
| MIPL_Q001R | 2: component substitution; also at 50% |
| MIPL_Q002R | 5: rotating the coordinate axes |
| MIPL_Q005R | 6: substitute the known range |
| MIPL_Q011R | 4: complementary-angle counterexample |
| MIPL_Q017R | 3: velocity and gravity at the apex |
| MIPL_Q024R | 3: speed conversion; 7: sight-angle reading, also at 50%; 8: answer |
| MIPL_Q027R | 5: 60° matching row |
| MIPL_Q031R | 5: expose the factor to maximize |
| MIPL_Q033R | 5: magnitude in the ground frame |
| MIPL_Q035R | 4: flight-time derivation |

The review led to removing the mobile sticky navigation that covered formula content, widening arrow hit areas, correcting incline and sightline geometry, separating angle labels from nearby strokes, and restricting responsive sizing to outer SVGs so nested calculation SVGs retain their geometry. The ledger now contains rendered final calculations rather than raw tool parameters. No obvious overlaps remained in the inspected frames. Body-width assertions alone cannot detect every possible internal SVG text collision; this is why the manual frame review is reported separately.

Screenshots are local inspection artifacts ignored by Git. No PNGs are included in the commit or uploaded. No API, database, legacy expander/load, deployment or fallback-file modification was used. Coverage of the other 53 questions is a routing plan, not a claim that their answers have been authored or verified.

I ran Node, Python/SymPy and Chromium/Playwright as listed above. Direct `file://` navigation could not be tested because managed Chromium returned `ERR_BLOCKED_BY_ADMINISTRATOR`; browser tests used a loopback static server with outside requests blocked. I did not test Firefox, Safari, physical phones, screen-reader output, printing, real weak-network behavior or student learning outcomes.
