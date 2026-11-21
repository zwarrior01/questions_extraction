# Section 6.1 — Introduction: teaching plan

## Decision and rationale

Use Designer A's story spine: **When does tracking one point stop being enough?** Keep its progression from particle model and rigidity through three motions, fixed-axis geometry, moving axes, and the orientation test. Take Designer B's explicit prediction checks, qualitative rolling-velocity decomposition in a stated ground frame, side-view inset, fixed-point comparison table, and final classification practice. These make the story usable when students must decide for themselves.

Both critiques support this merge. Resolve their concerns by giving rolling one focused explanation inside the three-mode lab, teaching fixed-axis geometry together, and making classification emerge from observed motion before discussing constraints. Reconstruct Fig. 6.6 with O and P at three instants, identical translational trajectories across panels, and explicit orientation angles. Name the potter's wheel and the full chapter roadmap so neither disappears.

Use the Creative's three-motion explorer and circle-path lab as the two main interactions. The rigidity comparison can be static; use a compact animated fixed-point comparison for precession and fan oscillation. Follow the phone-tested tabbed rolling pattern in toolkit.md. ChatGPT remains the only page writer; this plan requests the page through eight teaching turns.

## Scope and grounding

Read source/6.01.md and source/6.00-intro.md with chapter_plan.md, exemplar/map.md, both proposals, both critiques, and the Lead/prompts playbooks. Teach every 6.1 idea, definition, example and figure in original narration. The second source includes chapter-end material: incorporate its rigidity and motion recap here; retain the other summary topics, dimensions/units table, Points to Ponder and exercises for the destinations in chapter_plan.md. Introduce all chapter topics as a roadmap without deriving their later formulas.

**Exemplar assignment: none.** Include the requested PDF reference in prompt 1 for original figure inspection when Exemplar work is encountered; do not import later-section problems. The three worked classification questions are original, not Exemplar questions. No numerical worked example or derivation is present in 6.1. Explain the geometry and qualitative arrow cancellation step by step; defer centre-of-mass equations, cross products, angular-speed laws, torque, rolling speed relations and dynamics.

## Eight-turn teaching sequence and coverage

| Turn | Teaching move and source coverage | Concrete result |
|---|---|---|
| 1 | Sliding versus turning book; point mass of no size; limits for extended bodies; systems of particles; motion of the whole system and CM motivation; ideal rigid body and negligible real deformation | Narrated hook; marked-points rigidity sketch; wheels, tops, steel beams, molecules and planets, with warping/bending/vibration qualifications; complete chapter roadmap |
| 2 | Pure translation and rolling, Figs. 6.1–6.2; preliminary fixed-axis spin preview | Animated slide/spin/roll SVG with predictions, controls and velocity arrows; qualitative no-slip cancellation in the ground frame |
| 3 | Fixed-axis definition and examples, Figs. 6.3(a,b)–6.4 | Ceiling fan, potter's wheel, giant wheel and merry-go-round; circle-path lab with P1/P2 at different radii and heights, C1/C2 on the axis, perpendicular planes, and stationary axial P3 |
| 4 | Fixed point versus fixed line, Figs. 6.5(a,b); fixed-axis scope of chapter | Fixed ceiling-fan axis contrasted with top's fixed tip and precessing axis sweeping a cone, and oscillating fan's fixed pivot and horizontally swinging blade axis; comparison table |
| 5 | Fig. 6.6(a,b), O and P, Tr1/Tr2, three instants; rolling synthesis | Paired SVG snapshots on identical O trajectories: O1–O3, P1–P3, OP orientation to horizontal; alpha1 = alpha2 = alpha3 for translation, potentially unequal for combined motion; instantaneous velocity comparison |
| 6 | Observable classification criteria and source recapitulation | Motion comparison table and decision flowchart; distinguish fixed-axis motion from fixed-point moving-axis motion; retrieval question with feedback; bridge to CM in 6.2 |
| 7 | Apply concepts to three original questions, increasing challenge | Full worked solutions for sliding block, no-slip rolling cylinder and fixed-tip precessing top; final mixed classification check |
| 8 | Assemble and verify only this section's teaching | One HTML page, all interactions retained, queue T01 done after completion, commit on chatgpt/explain-notes only |

## Lab specifications

### Three motions

One large responsive SVG with Slide / Spin / Roll tabs, comparison captions, play/pause, reset and a scrubber. Use normalized 0–100% progress for sliding and 0–360 degree phase for spinning/rolling. Track material points A/B with persistent identities, show faint snapshots and an orientation marker. Slide a block down an incline without turning (Fig. 6.1); every instantaneous velocity arrow is identical even when speed changes. Spin about a laboratory-fixed axle as a visual preview. Roll a cylinder down an incline (Fig. 6.2), with clearly labelled ground frame and no-slip assumption. During rolling show centre, current top and current contact locations, translation/rotation contributions and resultants. The contact location is occupied by successive material particles: do not pin a material marker to it during animation. Use an arbitrary common velocity-arrow scale, without introducing numerical rolling equations. Pause to predict which arrows coincide and why cancellation occurs at contact.

### Circle paths

Animated fixed z-axis view with P1/P2 in different perpendicular planes and stationary P3 on the axis. Label circle centres C1/C2, perpendicular radii r1/r2, right-angle marks and axis. Perspective ellipses represent real circles; include an orthographic inset and clear viewing cue. Play/pause, reset and a labelled radius slider from 0 to 100% of a chosen reference radius update a selected point and its path. An accessible slider supplies the same operation as any drag handle. At r = 0 the circle collapses to a stationary point while the body keeps rotating. Do not teach speed-radius laws yet.

### Fixed point comparison

Show a ceiling fan with stationary line, top with stationary tip O and axis tracing a cone about the vertical, and table fan with stationary pivot O and an axis oscillating horizontally while blades rotate. Use play/pause and reveal controls. Keep the no-slipping-from-place-to-place assumption beside the top. These are qualitative source illustrations, not a torque/precession calculation or a full angular-velocity-vector construction.

## Physics safeguards and teaching tools

- Define rigidity by unchanged distances between **every pair** of particles, including under forces; one preserved distance alone is insufficient. Real bodies are approximate rigid bodies only for suitable questions.
- Pure translation concerns equality of all particle velocities **at the same instant**, not constant velocity over time or a straight trajectory. Orientation stays unchanged over the observed motion. One frozen orientation or a moment of zero spin alone cannot classify the whole motion.
- In rotation/combined motion point velocities generally differ; do not claim every pair must differ. The axial point is stationary in laboratory-fixed-axis rotation.
- The rolling contact point is instantaneously at rest **relative to the ground, only without slipping**. The cylinder's central axle translates in the laboratory: the rotational part can be described relative to the translating centre; its axle is not a laboratory-fixed line. State this explicitly when explaining the source's wording about rolling as fixed-axis rotation plus translation.
- Fixed-axis circles may have different centres, radii and planes. Each centre lies on the same axis, and radius means perpendicular distance to that line.
- Fixing one point does not fix a line. Keep the top's no-slip assumption local; distinguish fan blade spin from axis oscillation.
- Present the source's unpivoted/pivoted recap in its illustrated setting. Do not turn it into a universal theorem that any constraint forbids translation: a rolling surface contact is not a permanent fixed pivot. A freely spinning body can be described as rotation with zero translational component.
- The motion comparison table compares instantaneous point velocities, orientation, fixed points/lines and examples. The decision flowchart observes motion over an interval, then asks whether a stationary line, a fixed point with moving axis, or a translating reference point is involved. It must accommodate rest and insufficient information.
- Worked examples follow the prompts playbook in full: Given (symbols/units where present; state qualitative conditions when no numbers), To find, Picture, Idea and why (including tempting wrong criterion), numbered Steps, boxed Answer, Check, Common mistake. MCQs justify every option. Label the qualitative precession twist as extra challenge; do not invent numerical data.

## Delivery and verification

Target: explain_notes/chapter_notes_v3/phy11-rotation/6.01-introduction.html. Queue: explain_notes/chapter_notes_v3/queue.csv, row id T01. Commit to chatgpt/explain-notes only, never main or a PR. The final prompt scopes the page from the section-start message onward because the chat is shared across sections.

Use one self-contained HTML file with inline SVG/CSS/JS and KaTeX maths (bundle required rendering resources so the delivered page is self-contained). Retain every substantive explanation, sketch, worked solution and functioning lab from these turns. No raw LaTeX or Unicode combining vector arrows. Prefer KaTeX vectors or bold letters. Use the chapter's blue velocity arrows, labelled construction lines and consistent point identities; distinguish rolling contributions with labels/line styles as well as colour.

At 390 px, stack comparisons or use tabs, keep rendered SVG labels at least 12 px, avoid overlapping labels and clipped arrows throughout slider ranges, wrap tables safely, and use touch targets at least 44 px. Controls must be labelled and keyboard-operable, with useful paused/reset states and reduced-motion support. Verify tab changes, endpoints, play/pause/reset, changing contact identity, circular-path collapse at r = 0, angle equality, and source coverage before marking T01 done. Do not remove teaching depth to meet an arbitrary length target.
