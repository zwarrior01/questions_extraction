# Creative direction — Section 6.1: Introduction

## The hardest ideas

1. **Why a particle model stops being enough, and what “rigid” means.** A point mass hides the body's size, orientation and internal point-to-point distances. Students may also mistake an ideal rigid body for a claim that real objects never deform.
2. **Separating pure translation from rotation and their combination.** All points share one instantaneous velocity in pure translation; rolling looks like translation but points on it have different velocities. Orientation gives a useful visual test.
3. **What rotation about an axis means geometrically.** Students need to see that points trace circles in planes perpendicular to the axis, with centres on it, and that points on the axis stay fixed. They may confuse a fixed point with a fixed axis.
4. **A moving axis versus a fixed axis.** A spinning top or oscillating fan can rotate while its axis changes direction; this chapter mainly studies the special fixed-axis case.

## Options and specifications

### 1. “Same body, three motions” rolling explorer — top pick

**Format:** One interactive SVG with three tabs: *slide*, *spin*, *roll*. This builds on the successful rolling-velocity explorer in `toolkit.md` and the reference page, while making the comparisons explicit.

- **On screen:** A block/cylinder with marked points A and B in two faint positions, and a fixed horizontal reference line. The selected motion is shown large; a compact comparison strip keeps the other two modes labelled. In *slide*, two body snapshots have unchanged orientation and equal-length, parallel velocity arrows at A and B. In *spin*, show a body about a fixed axle, with circular paths and tangent velocity arrows at two off-axis points. In *roll*, show a cylinder moving right with centre, top and contact points highlighted; draw a blue translation arrow and an orange rotational contribution at each point, plus their green resultant.
- **Controls:** Three thumb-sized tabs; a play/pause button; a scrubber over one cycle with a 0–360° range in the spin and roll tabs. No numerical speed slider is required: the source is qualitative here.
- **Live change:** Animate the body and point markers. In slide mode every point arrow remains identical and the marked AB orientation stays fixed. In spin mode marked points trace circles and their instantaneous arrows remain tangent. In ideal no-slip roll, show the centre moving forward, the top point's resultant forward, and contact point's translational and rotational arrows cancelling at that instant. Keep arrow scale consistent within each view.
- **Labels:** “pure translation”, “rotation about fixed axis”, “translation + rotation”, “same velocity at this instant”, “orientation unchanged”, “axis”, “circular path”, “translation”, “rotation”, “resultant”; in rolling view, “contact: zero instantaneous velocity (no slipping)”. Mark that the rolling velocity cancellation is relative to the ground and an ideal no-slip illustration.
- **Notice:** Same body can translate without turning, rotate around an axle, or do both. Translation alone preserves orientation and gives every point the same instantaneous velocity; rolling does neither.
- **Ask while playing:** “Pause at one instant: which two marked points have the same velocity, and how can you tell?”

### 2. “Circle paths around an axis” perspective lab

- **On screen:** A perspective cylinder/disc rotating around a vertical fixed axis. Three marked particles lie at different perpendicular distances from the axis, including one on the axis. Draw their circular paths in separate horizontal planes perpendicular to the axis, using dashed ellipses to indicate perspective; show a small side-view inset to clarify that the path planes are perpendicular. The axial point remains stationary.
- **Controls:** A play/pause toggle and a drag handle to move a highlighted particle radially from the axis to the rim. Keep the axis fixed.
- **Live change:** The highlighted particle's path radius grows/shrinks with its perpendicular distance. At zero distance the path collapses to a point; rotation can continue without moving that point.
- **Labels:** “fixed axis”, “plane perpendicular to axis”, “centre on axis”, “perpendicular distance r”, “r = 0: stationary”. Do not introduce speed-versus-radius claims here; later sections develop those relations.
- **Notice:** The circles need not lie in the same plane, but each plane is perpendicular to the same axis and has its centre on that axis.
- **Ask while playing:** “Drag the point onto the axis. What happens to its circle and why?”

### 3. “One point fixed or one line fixed?” predict-and-reveal

- **On screen:** Two simple side-by-side scenes: a spinning top with its tip fixed while its axis sweeps a cone, and an oscillating fan whose pivot O stays fixed while the fan's spin axis swings sidewise. Include a ceiling fan as the fixed-axis contrast.
- **Controls:** Tap-to-reveal labels “fixed point”, “axis direction”, “precession” (top only), “oscillating axis” (fan), and “fixed axis” (ceiling fan). Optional play/pause loops the changing axis while the pivot remains anchored.
- **Live change:** The top's axis sweeps around vertical through its fixed tip; the fan's blades turn while the entire axis swings in a horizontal plane about O. The fixed ceiling-fan axis remains in one direction.
- **Labels:** “tip/contact fixed”, “pivot O fixed”, “axis changes direction”, “precession”, “fixed axis”. State that the top is assumed not to slip from place to place.
- **Notice:** Fixing a point does not fix an entire line. The chapter mainly restricts its study to the simpler fixed-axis case.
- **Ask before reveal:** “If the tip stays put, must the top's rotation axis stay pointed in the same direction?”

### 4. Rigid idealisation: “What stays the same?”

- **On screen:** A pair of marked particles A and B on a simple beam, plus a flexible real-world beam shown under load as a slight deformation. Put a distance marker AB on both ideal and real examples.
- **Controls:** A two-position toggle: “ideal rigid model” / “real body under force”.
- **Live change:** In ideal mode, move and turn the beam while AB remains unchanged. In real mode, show a small bend and a slightly changed AB distance, with the caption “deformation often negligible for this model”.
- **Labels:** “distances between every pair of particles stay constant (ideal)”, “real bodies deform”, “negligible deformation: treat as rigid”.
- **Notice:** Rigidity is an approximation useful for wheels, tops, beams, molecules and planets in situations where warping, bending or vibration can be ignored.
- **Ask while toggling:** “What assumption lets us keep using the rigid-body model for this beam?”

## Phone notes

- Design each SVG for a 390 px viewport, using a `viewBox` that scales cleanly; keep all text at least 12 px and inside the viewBox. Check labels against arrows, points and controls in every tab/state so none overlap.
- Put tabs and play controls in a wrapping row with at least 44 px touch targets. Use a slider only where dragging adds real understanding; make the drag handle large and also keyboard-operable.
- Keep the rolling lab to one main view at a time with compact comparison labels, rather than three narrow diagrams. The toolkit says the rolling lab worked on phones; preserve that tested pattern. Do not use Unicode combining vector arrows over letters, which failed on phones; use clear SVG arrowheads and KaTeX/bold notation if needed.
- Avoid wide tables in the interactive area. If a comparison table is used in the written page, wrap it in horizontal scrolling on small screens.

## Top picks

1. **The three-motion rolling explorer** is the strongest anchor because it makes the central classification visible and demonstrates why rolling is not pure translation. It reuses a phone-tested pattern, with mode tabs to prevent visual clutter.
2. **The circle-paths lab** directly shows the defining geometry of fixed-axis rotation, including the often-missed stationary point on the axis and different perpendicular path planes.

Use the fixed-point/fixed-axis reveal as a brief extension or checkpoint if space allows. The rigid-body toggle can be a static two-panel visual if the page is already long; it should still explicitly distinguish the ideal definition from real deformation.
