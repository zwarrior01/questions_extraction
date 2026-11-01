# Solution v2: one visual argument at a time

Entry point: `frontend/solution_v2/index.html`. Select any of the ten examples. Everything is an ordinary local script or stylesheet referenced relatively; no build is required to view the checked-in bundle. Keep the repository directory structure. No API client, fetch, remote font, CDN, database operation or upload is used by the page.

## The problem

The old material makes the student extract structure from prose. A given, a goal, a formula and a conclusion can look like consecutive paragraphs. The previous free design improved reading, reflection and navigation, but its diagrams were largely separate explorations and its arithmetic did not visibly transform. This version makes **the scene, its diagram focus and its calculation share state**.

The working surface has a diagram and a quantity legend, then one short scene. Given and Find are separate scenes. Givens are separate rows. Each subsequent scene has one teaching job: a substitution, a calculation, an inference, a claim, a match or a derivation. There are 75 scenes across ten independently reviewed samples. The original question and options remain available above the working surface; a ledger preserves the complete argument below it.

## What the student does

1. Read Given with its diagram. Tap a quantity row or legend chip to light its geometry.
2. Move to Find. The unknown's part receives focus.
3. Use Next/Back or the scene strip. On a calculation, the first formula is already visible.
4. Play or scrub the transition. The existing maths tool changes symbols into values or introduces the next valid line. The related diagram quantity is highlighted during substitution. Completion is reversible; moving back restores the previous scene from immutable data.
5. Tap a diagram part to visit the corresponding working scene. SVG arrow hit areas are widened invisibly; keyboard activation works too.
6. Finish at an explicit answer or part result. Open the ledger to compare earlier steps without replaying the lesson.

The clock is **teaching progress**, not physical time. This distinction matters: a substitution transition and a ballistic trajectory are not the same clock. Moving markers in the schematic scenes illustrate progress along a path; the labels never claim elapsed seconds.

No compulsory autoplay, audio, scoring, decorative rewards or counters. Reduced-motion mode advances by discrete explicit taps. Playback pauses on tab hiding and question changes. Controls have native keyboard behavior. A single main page scroll replaces competing vertical scroll panels. On a phone navigation follows the calculation so it does not cover the formula; on desktop the figure stays beside the working.

## Per family

### Numericals

Given → Find → formula → substitution → calculation → answer. Several distinct calculations get several scenes, never three tiny tool canvases in one block.

- **4.1:** coloured components enter `formula_sub`, `calc_lines` verifies the zero product, and `trig_value` reads acos(0).
- **4.5:** cancel the shared speed/gravity symbolically; read sin30 and sin90; use `frac_div` on 1/(1/2); substitute 50 and calculate 100. The figure has normalized geometry, not an invented physical speed.
- **4.24:** two `unit_convert` scenes precede the free-fall formula. Carry t = 50√6/7 and x = 10000√6/7 exactly through the derivation. Only the final non-special inverse tangent is approximate. With explicitly assumed g = 9.8 m/s² it is 23.2029118038°, displayed as 23.20°.
- **4.33:** first subtract the observer's horizontal velocity; then use the 45° triangle; finally return to the ground frame and form √(5²+5²). Result: 5√2 m/s, 45° north of downward vertical. The sample's “5 m/s ≠ 5√2 m/s” is replaced with a complete answer.

The existing `formula_sub`, `calc_lines`, `frac_div`, `trig_value`, `unit_convert` and `derive_steps` do the calculation transitions. There are no elementary bar models, counters or algebra tiles.

### Conceptual

A claim is paired with a changing or focused diagram and one to three short lines of evidence. Its verdict appears at the end of the scene transition, not as an unexplained green check.

- **4.2:** heat changes a scalar; charge can be negative; temperature can vary spatially; rotating axes leaves a scalar unchanged. These are four distinct visual tests, not the same arrow with four paragraphs.
- **4.11:** a 60°/30° counterexample separates height, time and range. Energy is not ordered by height: equal masses and launch levels give equal energy; masses are otherwise unspecified. Each multi-correct claim is tested independently.
- **4.17:** the active point moves from A to B to C across scenes. Velocity changes tangent direction while gravity remains downward. Given/Find do not already show the answer arrows.

Single-correct, multi-correct and true/false all use the same evidence-backed claim scene. Assertion–reason uses three such scenes: assertion truth; reason truth; whether the reason actually explains the assertion. The third verdict must be authored independently, never inferred just because both statements are true. The ten supplied samples contain no assertion–reason question, so that flow is a design contract, not a claimed eleventh solved example.

### Derivations, matching and longer responses

- **4.27:** one match row at a time, with the corresponding angle drawn and read by `trig_value`. Use cosθ = (A·B)/8. The source's (A·B)/cosθ intermediate is removed because it is undefined for the 90° row. The answer scene keeps all four pairs together.
- **4.31:** labelled (a)/(b)/(c) scenes connect axes, nonzero flight-time root, along-plane range and optimal angle. The original part order is explicitly retained in the phase labels even though solving time first is convenient.
- **4.35:** component addition precedes angle, time and range. The angle is stated with atan2 to preserve the quadrant; a simple tangent equation is used for the derivation. Running direction and equal endpoint heights are explicit assumptions.

Long written answers should be authored as claim → evidence/figure → consequence, with the full argument in the ledger. Multipart questions have part-labelled scenes and a collected answer. There is no fixed maximum count that forces unrelated ideas back into a paragraph.

`COVERAGE.md` routes **all 63 source questions** from both chapters. Only the ten samples are authored answers. Examples requiring specialized additions include 3.24 (piecewise velocity and closest approach), 3.25 (cycle integrals and first arrival), 3.23 (part-by-part estimates and missing arrival-rate condition), 4.29 (projectile constraint at a hill), 4.34 (separate relative-velocity triangles per subpart) and 4.37 (route comparison/optimization). Graph-dependent 3.1/3.8/3.12 and 4.3 require sufficient source geometry before assigning a key. The routing table is not a mass-generated answer key.

## Colour rule

Stable **quantity/provenance identity** controls colour. A and its two components share blue; B and its components share amber. The same identity is used in text buttons, diagram parts and substituted numbers. The adapter maps the maths tool's local `c` slots to those identities without changing the library. Derivation glyphs matching known quantities receive their colour; neutral algebra and operations remain neutral.

This slightly broadens “one colour per quantity”: in the two-launch example, the angle and range belonging to launch 1 share its provenance colour, as do launch 2's angle and range. Their symbols distinguish them. This avoids exhausting colours while making it clear which observation supplies each value. Numeric substitution keeps the source colour instead of assigning a new colour to a result merely because it is the last line. Green claim backgrounds mean verdict state; they are separate from labelled quantity strokes.

## Comparison with the three examples

- **Liked scroll-linked physics page:** retains reciprocal links, quantity legend and scene-local visual focus. Replaces hand-coded paragraphs/formulas with data scenes and real maths tool transitions. Uses ordinary page scrolling rather than a second nested vertical story scroller.
- **Liked Q537 numerical page:** retains progressive calculations and a live scrubber, but separates physical parameters from teaching progress. No rounded intermediate is silently recycled. The source question's constants are not adjustable by default.
- **Free-design straight-line chapter:** retains readable type, source caveats and a persistent argument. Removes the prediction/quiz/takeaway sequence from the primary path because the present brief prioritizes silent visual teaching. Short linked lines replace paragraph-first reasoning; formula substitution is an actual transition.

## Rejected and corrected during review

- A decorative transition between static answer cards would not explain substitution; the existing maths engines are used instead.
- A single long scene containing all the imported maths blocks made each tool too small. Each now owns a scene.
- The original generic result palette conflicted with quantity colours. An adapter remaps substitution slots and single-quantity results; equations' named quantities retain their identities.
- A sticky mobile navigation bar covered part of a formula. It now follows the working rather than floating over it.
- Thin SVG arrows were hard to tap. Invisible stroke hit areas and keyboard activation were added.
- The initial incline sketch's launch arrow and path tangent disagreed. They now derive from the same launch geometry. The sightline sketch uses the same rise/run ratio as its exact calculation. Equal rain components use equal pixel lengths.

The design is a reviewable prototype, not evidence of improved learning. There was no student study.

## Verification

See `TEST_REPORT.md` for commands, outputs, visual review and limitations. The old solution page, old notes/math files and recipe expander remain untouched. New custom tools are documented in `TOOLS_ADDED.md`; the authoring and conversion contract is in `MIGRATION.md`.

I ran Node content/tool checks, Python/SymPy physics and conversion checks, and Chromium/Playwright browser checks at 320, 400 and 1000 px. Direct file:// navigation was blocked by managed Chromium policy, so browser tests used a loopback static server with outside requests prohibited. I did not test Safari, Firefox, a physical phone, screen-reader output, printing, real weak-network performance or student learning outcomes.
