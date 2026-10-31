# Pass 1 — Motion in a Plane: solution-tool plan

**Scope:** NCERT Exemplar Class 11 Physics, Motion in a Plane, 37 source questions (4.1–4.37).
**Source:** `experiments/exemplar_terra/final/motion_in_a_plane.json` on `claude/exemplar-phys11-final`.
**Status:** PLAN ONLY — no values entered, no answers, no solutions, no question source edits, no database or API model calls.

Only registered figure-tool names from `frontend/notes/figures-phys.js` and maths-block tools from `experiments/solution_player/explain_tools/maths.json` and `frontend/notes/figures-sci.js` appear in the plan. A `needs_new_tool` entry names missing capabilities, **not** a tool available now. Tool arrays contain unique names per question, so counts below are number of questions using each tool, not number of eventual solution steps.

## Figure tools planned (question counts)

| Registered figure tool | Questions |
|---|---:|
| `vector_diagram` | 20 |
| `projectile` | 14 |
| `vector_add` | 9 |
| `circular_motion` | 4 |
| `dot_product` | 4 |
| `path_limit` | 4 |
| `cross_product` | 3 |
| `vertical_throw` | 1 |

## Maths tools planned (question counts)

| Registered maths tool | Questions |
|---|---:|
| `eq` | 26 |
| `square_root` | 5 |
| `sci_notation` | 1 |

## Kind distribution

- `concept`: 10
- `proof`: 10
- `numerical`: 9
- `graph`: 5
- `match`: 3

## Requests for missing tools

- **Q4.5:** Animated exact trigonometric value/identity maths tool for comparing projectile ranges at given angles.
- **Q4.9:** Symbolic 3D vector triple-product maths tool supporting nested cross products and scalar triple products.
- **Q4.12:** Interactive parabolic-track-to-projectile handoff figure with energy state along both phases.
- **Q4.20:** Symbolic vector triple-product maths tool that exposes the direction of a cross of a cross.
- **Q4.22:** Linked unit-conversion maths tool for changing speed units during relative-motion construction.
- **Q4.23:** Projectile figure tool with air resistance, asymmetric trajectory and changing velocity arrows.
- **Q4.24:** Inverse-trigonometric maths tool for deriving a sightline angle from a displacement ratio.
- **Q4.25:** Animated compound unit-conversion maths tool for periods and orbital distances.
- **Q4.27:** Exact trigonometric angle-value maths stepper for dot-product matching.
- **Q4.28:** Exact sine-value maths stepper for cross-product matching at special angles.
- **Q4.29:** Projectile obstacle-clearance figure with a movable launch point, hill and flight-time comparison.
- **Q4.31:** Inclined-plane projectile figure that shows trajectory-plane intersection and evolving range on slope.
- **Q4.32:** Elastic rebound on an inclined plane coupled to subsequent projectile flight.
- **Q4.33:** Inverse-trigonometric direction maths tool for relative-velocity triangles.
- **Q4.35:** Inverse-trigonometric maths tool for the effective launch angle after vector addition.
- **Q4.36:** Rotating polar-basis figure and symbolic vector time-derivative maths tool.
- **Q4.37:** Weighted-region path-time comparator figure with sand square and boundary-only routes.

## Question text / metadata requiring attention before Pass 2

- **Q4.9:** Option text combines a scalar triple-product expression with an apparent unrelated implication; check against printed source before authoring a solution.
- **Q4.11:** Energy-comparison option may require a shared mass or reference-height assumption not stated; check meaning rather than assume it.
- **Q4.12:** A parabolic track written as y=x² is dimension-sensitive and its diagram has several labelled positions; check source figure and intended scale.
- **Q4.29:** 'Shortest time' with a movable cannon could mean travel time plus flight time; verify wording and intended interpretation.
- **Q4.31:** Source includes 'parobola' and 'differrent' in the hint; preserve verbatim until the original PDF is checked.
- **Q4.32:** Question text says 'where if will hit second time'; verify whether this typo is printed or is transcription damage.
- **Q4.33:** Input section is empty and question type is 'short' despite calculated speed/direction; flag source metadata for review.
- **Q4.34:** Input section is empty and part lettering nests a second (a)/(b) inside part (b); check printed nesting and metadata.
- **Q4.35:** Input section is empty and the request is a symbolic multi-part derivation; confirm its LA placement.
- **Q4.36:** Input section is empty; long polar-coordinate derivation needs careful vector/calculus transcription check.
- **Q4.37:** Input section is empty; square figure labels and speed-region boundary need source-image review.

## Planning rules for Pass 2 (not performed here)

- Each question with a given figure or with a required sketch uses a registered figure tool (possibly multiple); for specialized unsupported behaviour the request above is mandatory and the nearest existing tool is also listed.
- All arithmetic, rearrangement, formula substitution, and decimal/scientific-number work must go through the listed maths blocks. Any trigonometric, vector-calculus, optimisation, or unit-conversion calculation that lacks a specialised tool must be addressed before writing a solution; do not type a computed result unsupported by a tool.
- When making solutions later, use a pinned figure, linked maths `in`/`out` transitions, and option-specific explanations; do not generate values or solutions in this pass.
- `match` uses the existing `MTCH_Q001` layout; conceptual MCQs use `CONC_Q001`; open responses follow `OPEN_Q001`; calculation-heavy solutions use numbered 3.0 maths steps.
- No edits to the catalogue, source question JSON, PDF, or any other branch were made.

## Integrity checks

- Exactly 37 unique plans in original question order; all printed numbers 4.1 through 4.37 are present.
- All figure names checked against the registered Physics catalogue, and all maths names checked against the maths-block schema and registered Science arithmetic tools.
- Every source question flagged `has_figure` has at least one planned registered figure tool.
- There are no calculation inputs, numeric operands, answers, result values, or solution steps in `plans/motion_in_a_plane.json`.
