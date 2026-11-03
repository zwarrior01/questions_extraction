# Independent chapter tools

All runtime tools are original, in `tools.js`, exposed through `ChapterTools`.
No existing repository rendering/motion tools were read, imported or reused.
Inputs are plain JSON; outputs are SVG or DOM. Theme values come from documented
CSS variables (`--accent`, `--wash`, `--ink`, `--muted`, `--gold`). SVGs have an
accessible title and viewBox. They contain no question wording in their code.

| Tool | What it does / JSON input | Questions | Limits |
|---|---|---|---|
| `svgCanvas` | Accessible SVG root. `{label,width?:340,height?:220}` | All figures indirectly | Canvas primitive only; no layout engine. |
| `significantDigits` | Highlights measured characters. `{value:string,significant:number[]}`; indexes are zero-based | 2.1 | Caller decides significance; does not infer it. |
| `measuredRectangle` | Proportional rectangle with enlarged edge uncertainties. `{length:number,breadth:number,error:number}` | 2.5 | Positive dimensions; labels currently assume cm; uncertainty strips are schematic. |
| `angularSize` | Sightline geometry for apparent diameter. `{nearLabel:string,farLabel:string,ratio:number}` | 2.25, 2.29 | Schematic, not astronomical scale. `ratio:1` selects the Earth/Moon layout; this is a one-off adaptation that should become a general observer/disc scene specification. |
| `vernierScale` | Geometrically accurate spacing of first ten main and vernier intervals. `{main:number,vernier:number,count:number}` | 2.28 | Not a draggable measurement simulator; whole-scale count is labelled rather than squeezing 50 marks into phone width. Units currently mm. |
| `arcSector` | Radius and sector arc with true central angle. `{radius:number,angle:number,radiusLabel:string,angleLabel:string,arcLabel:string}`; angle in degrees | 2.32 | Radius is metadata, drawing scaled to fit. Layout designed for small positive angles, not arbitrary reflex angles. |
| `solidAngle` | Normal-view small-area sightline schematic. `{areaLabel:string,distanceLabel:string}` | 2.33 | No integration for finite patches; perspective is illustrative. |
| `orbitDiagram` | Concentric planet and circular orbit; labelled R, r, M, g and T. `{planetRadius:number,orbitRadius:number}` in SVG units | 2.41 | Circular orbit only; fixed label locations. |
| `dilutionDiagram` | Two dilution containers with labelled acid fractions. `{stages:[{label:string,fraction:string},...]}` | 2.42 | Two stages; does not derive concentrations. Transfer label currently fixed at 1 mL → 20 mL: another one-off that should become input data. |
| `calculationFlow` | DOM containing static, accessible calculation lines. `{kind:'arithmetic'|'symbolic',rows:[{tokens:[{id,text,from:string[]}],relation?:'='|'≈'}]}` | All questions with working, listed below | Text tokens and stacked rational fractions; not a general equation typesetter. No LaTeX or CAS. |
| `digitsRoll` | A decorative digit reel settling on the provided exact text. `{text:string}` | Numeric transformations, via scrollLineage | Supports signed decimals and rational fractions. Rolling glyphs are aria-hidden; static text retains the correct accessible value. The controller supplies progress. |
| `scrollLineage` | Activates scroll-scrubbed token movement, split/merge paths, cancellation and digit rolling. `{flows:[{elementId:string,data:CalculationFlowInput}],showAll?:boolean}` | All worked calculations | Referenced DOM IDs must exist. Returns a hidden DOM controller with `setAll(bool)`, `refresh()` and `destroy()` methods. Motion assumes a normal vertical document and the provided CSS, not nested scrolling containers. |

Calculation tools are used in the following questions.
 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8,
2.9, 2.10, 2.11, 2.12, 2.13, 2.15, 2.16, 2.17, 2.18, 2.20, 2.22, 2.23,
2.25, 2.27, 2.28, 2.29, 2.30, 2.31, 2.32, 2.33, 2.34, 2.35, 2.36, 2.37,
2.38, 2.39, 2.40, 2.41, 2.42, 2.43, 2.44. Purely verbal questions do not
receive decorative calculation animations.

## Token lineage contract

Each row has unique token IDs. `from` refers only to IDs in the preceding row.
An unchanged token carries itself forward. Several source IDs feeding one target
make a merge; one source feeding several targets makes a split. An empty list
introduces a symbol. The exact arithmetic author expands powers and reduces one
operation per row, preserving all remaining operands. Coordinates are measured
from real laid-out spans, so wrapping at phone width does not change identity.

The controller derives progress from row position: reveal begins at 80% of
viewport height and completes over 150 px of scrolling. No timer queues exist;
reverse scrolling reconstructs the same state. Completed text remains real DOM.
Reduced motion shows every line with no overlays. A manual show-all mode, print
styles, and static HTML without JavaScript provide alternative access.

Arithmetic lineage is derived from an expression tree. Symbolic lineage is
editorial: matching terms carry forward and unmatched groups transform together.
This is less granular than an algebra-aware simplifier, especially in 2.40.
Cancellation is indicated during transitions; there is no general symbolic
proof engine. Review symbolic mappings before reuse in other chapters.

## Authoring / build tools

- `author.py`: content plus `calc(prose, expression, rounded?)`, `chain(prose,
  *lines)` and `fig(name, **JSON)` builders. Rational arithmetic uses `Fraction`.
  Small positive powers split into repeated multiplication. Non-rational roots
  and dimensional relationships are explicitly authored and separately checked.
- `build.py`: writes the inline HTML, including a static fallback equivalent to
  `calculationFlow`, then hydrates with the JavaScript tool. Questions remain
  separate data in `questions.json` and an embedded JSON block.
- `check.py`: independent exact evaluation of all numeric working, rounding,
  lineage references, cross-step joins, key dimensional vectors, and the build.
- `browser_test.cjs`: QA-only Playwright runner; it is not part of the page.

## What should be generalized next

The two special diagram labels/layouts above should become full scene data.
A dimension-vector editor could generate symbolic explanations with the same
semantic precision as arithmetic. Long exact fractions are correct but demanding
for beginners; a deliberate significant-figure/guard-digit teaching control would
be better than hiding intermediate precision. Theme and jump-menu behavior lives
in build.py's page assembly and is intentionally not presented as a physics tool.
