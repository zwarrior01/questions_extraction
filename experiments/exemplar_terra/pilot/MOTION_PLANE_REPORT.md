# Motion in a Plane pilot: 4.1–4.10

Eight solutions are authored and checked. Two questions are held for source review, with blank answers and no invented keys. Nothing was loaded, published or uploaded; no database writes or model API calls were made. Work stops at 4.10.

Branch: `codex/exemplar-pilot-mplane`, based on `claude/exemplar-pilot-base` at `f349576`.

The first question-group commit is `9664e295747339d97fa9156bc0439bfbddfa55e8` (4.1–4.5, including the 4.3 hold). The next commit contains 4.6–4.10, the second hold and this report. The pushed head hash is supplied with the handoff.

## Results

“Browser PASS” means the unchanged `tests/browser_check_tools.py --only <id>` passed at 390×844 and 1280×800, in both light and dark themes. Checks were run against the local solution page served on port 8027. Each authored question has a source spec in `experiments/solution_player/questions/` and a generated counterpart in `frontend/solution/data/`.

| Question / solution id | Answer obtained | Figure tool(s) used | Maths tool(s) used | Build | Browser | Doubt or limitation |
|---|---|---|---|---|---|---|
| 4.1 / MIPL_Q001 | (2), 90° | `vector_diagram` | `eq`, `trig_value` (`acos 0`) | PASS | PASS | Analytical vector addition is the nearest available chapter subtopic; no scalar-product subtopic was returned. |
| 4.2 / MIPL_Q002 | (4), invariant under rotation of axes | None; `compare` and text suffice | None; no calculation | PASS | PASS | Nearest available introduction subtopic. Spatial uniformity, sign and conservation are explicitly distinguished. |
| 4.3 / MIPL_Q003 | **Held; no key assigned** | `vector_diagram` would fit after the source is confirmed | None | Not run | Not run | Original Figure 4.1 is missing. The note does not determine whether v points down-right, down-left or vertically down. |
| 4.4 / MIPL_Q004 | (2), along positive X | `vector_diagram`, changed with the step | `trig_value` (`cos 0°`) | PASS | PASS | Fixed vector magnitude is implicit in the component comparison. Drawing scale does not assign a physical magnitude. |
| 4.5 / MIPL_Q005 | (3), 100 m | `vector_diagram`, launch directions 15° and 45° | `eq` for doubled angles, `trig_value` for the sine factors, `ratio_tape` for the ranges | PASS | PASS | Assumes level endpoints, no drag and uniform gravity. The stock projectile tool requires a numerical launch speed, which was not invented; request filed. |
| 4.6 / MIPL_Q006 | (2), impulse and oriented area | `vector_diagram`, force then surface normal | None; no calculation | PASS | PASS | “Area” is interpreted as the conventional oriented planar area vector. Unsigned area magnitude alone is scalar; the solution says so explicitly. |
| 4.7 / MIPL_Q007 | (4), equal path lengths in equal intervals | `circular_motion`, different positions and a complete lap | None; conceptual counterexamples | PASS | PASS | The circle is an allowed example, not an assumption about all constant-speed paths. |
| 4.8 / MIPL_Q008 | (3), acceleration is in the plane | `path_limit`, curved acceleration view then straight velocity view | None; conceptual argument | PASS | PASS | Fixed speed does not bound the turning rate. A misleading degenerate acceleration view is avoided and reported. |
| 4.9 / MIPL_Q009 | **Held; no unique key certified** | None authored; source hold | None in a student spec | Not run | Not run | Option (2) is false, but the malformed fourth option prevents certifying a unique false choice as printed. See the hold note. |
| 4.10 / MIPL_Q010 | (4), A·B ≤ 0 | `vector_diagram`, equal-radius endpoints and translated B | `eq`, `algebra_tiles` | PASS | PASS | The magnitude expansion is a standard stated identity. Existing tools animate the subsequent scalar algebra; they do not automatically prove vector identities. Request filed. |

The two skipped questions are deliberately absent from the solution-page index. The intake sheet retains all ten rows in the original order, with ids `MIPL_Q001` through `MIPL_Q010`. Question text and options match the supplied final JSON, which has not been edited. Wrong options in each authored solution have their own `why_wrong`; every maths block has checked `in` and `out` links.

The source reasons for the holds are in [MOTION_PLANE_HOLDS.md](MOTION_PLANE_HOLDS.md). In particular, 4.9's fourth option is not silently repaired. With C = 0 and B = −A ≠ 0, its equality before the implication arrow holds but its conclusion about squared magnitudes fails. If all three vectors are silently assumed nonzero, its antecedent is impossible and the implication is vacuous. Source confirmation is needed.

## Validation output

Final build result lines, verbatim:

```text
MIPL_Q001: PASS (0 error(s))
MIPL_Q002: PASS (0 error(s))
MIPL_Q004: PASS (0 error(s))
MIPL_Q005: PASS (0 error(s))
MIPL_Q006: PASS (0 error(s))
MIPL_Q007: PASS (0 error(s))
MIPL_Q008: PASS (0 error(s))
MIPL_Q010: PASS (0 error(s))
```

The final per-question browser runs each ended with the literal output:

```text
PASS
```

All eight runs checked the gate, every beat and Next transition, rewinding, answer keys and wrong-option ordering, figure rendering and word links where present, KaTeX, console errors and horizontal scrolling. There were 32 viewport/theme combinations in total. The localhost `/api/solutions/` fallback 404s are expected by this test; no unexpected missing files were reported.

Read-only intake check, verbatim:

```text
MIPL_Q001  solved  solution builds; next: load
MIPL_Q002  solved  solution builds; next: load
MIPL_Q003  skip
MIPL_Q004  solved  solution builds; next: load
MIPL_Q005  solved  solution builds; next: load
MIPL_Q006  solved  solution builds; next: load
MIPL_Q007  solved  solution builds; next: load
MIPL_Q008  solved  solution builds; next: load
MIPL_Q009  skip
MIPL_Q010  solved  solution builds; next: load
{'solved': 8, 'skip': 2}
```

“Next: load” is the checker's standard message. Load was not run. The skip lines have empty check cells; their reasons are preserved in `notes` and the hold document.

Independent source/key/link audit:

```text
Pilot audit: PASS (10 source rows; 8 authored solutions; 2 explicit holds)
```

Independent exact SymPy verification, in addition to the figure/equation engines used in the student solutions:

```text
Magnitude identity residual: 0
Triple product under A+B+C=0: 0
Given vectors scalar product: 0
Exact range ratio: 2
Exact new range: 100
Scalar product from magnitude condition: -s/2
```

Manual phone review included steps and answers for every authored solution. A focused final review confirmed the 45° launch in the new-range step, the surface-normal arrow for area, a straight-path velocity view without a false Δv arrow, and the correct head-to-tail B chord in 4.10. Screenshots and full run logs remain in the local scratch folder `work/mplane/`; they are not source files or uploads.

## Changes to the proposed tool plan

- **4.1:** use `vector_diagram` for the supplied Cartesian arrows. A numerical `dot_product` picture would need magnitudes that the component calculation does not need. `eq` evaluates the component products and `trig_value` reads the angle from zero cosine.
- **4.4:** use the symbolic-looking resolution arrows of `vector_diagram`, with no physical magnitude displayed. The cosine value is supplied by the existing exact tool.
- **4.5:** no new trigonometry tool is needed; `trig_value` already supports both doubled-angle sine values. Use `ratio_tape` for the exact range proportion. Use a launch-direction sketch rather than inventing the speed and gravity inputs required by `projectile`.
- **4.6:** add a surface-normal picture to make the oriented-area convention explicit.
- **4.7:** use `circular_motion` for the closed-trip counterexample and changing velocity directions. No numerical radius or speed is supplied.
- **4.8:** use `path_limit` to show that two velocities and their difference remain in the plane, then show a straight path. Uniform circular motion alone would be too special for the general statement.
- **4.10:** the available scalar equation engine and algebra tiles give the working after scalar terms are explicitly named. A symbolic vector-identity stepper is still missing.

**Three tool requests** were added to `experiments/notes_gen/FIGURE_REQUESTS.md`: symbolic projectile inputs (4.5), symbolic vector identities/triple products (4.9–4.10), and the zero-Δv case of `path_limit` acceleration (4.8). No figure or maths tool code was edited.

## What did not work as written

1. The base commit advertises `pilot/motion_in_a_plane_pilot.csv`, but it is absent from its Git tree. The repository's broad `*.csv` ignore rule also hides that location. A blank-answer pilot CSV was reconstructed from the first ten checked-JSON rows, imported with batch `exemplar_phy11_ch4` and prefix `MIPL`, and explicitly added to this branch. No source text, options or supplied key was changed; the source has no key.
2. Figure 4.1 is not included, and the saved note is insufficient to recover v's horizontal sign. Attempts to retrieve the original official PDF returned HTTP 503. No external solutions or answer keys were read. The missing input and malformed 4.9 option were raised during work; no confirmation arrived before this report.
3. `.venv/bin/python` has the intake database dependencies but lacks SymPy and Playwright. The installed system Python has them. Builds used system Python; the final `.venv` intake check used the installed system site-packages path through `PYTHONPATH`. No dependency or checker code was changed.
4. The installed Playwright package has no downloaded Chromium at its default path. A temporary launcher ran the repository's unchanged `browser_check_tools.py` with `/usr/bin/chromium`; all assertions and viewport/theme loops were preserved.
5. Phone Next transitions skipped some maths beats when calculations shared a step, and with the initial extra equation for the common projectile factor. The final range solution uses five short steps with one maths block each and the existing ratio tool. This exceeds the guide's usual 2–4 steps by one, remains inside the schema's eight-step limit, and passes the unchanged browser test.
6. The maths input-linker can wrap an unbraced exponent's digit and break KaTeX. In 4.10, the input coefficient is now introduced as a separate `$2$`, and authored powers have braces. Final KaTeX checks pass.
7. Step figure overrides are applied to the base, not accumulated from preceding steps. Needed figure states are therefore repeated explicitly. Also, `vector_diagram` did not resolve a named tail when combined with an explicit `to` endpoint; explicit coordinates give the intended chord in 4.10. These are author-data workarounds, not library edits.
8. The introductory subtopic is the nearest available match for scalar classification, and analytical vector addition is used for scalar-product work. The more substantial subtopic stretches are noted in the intake sheet. No owner pattern codes were supplied or invented.

Waiting for review and source clarification for 4.3 and 4.9. No work on 4.11 onward has started.
