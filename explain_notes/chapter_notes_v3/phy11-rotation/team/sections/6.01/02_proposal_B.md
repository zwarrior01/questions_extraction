# Designer B proposal — Section 6.1: Introduction

## Story spine

**Exam question:** Given a marked extended body and its motion, can we identify what a particle model hides and classify the body's motion from point velocities, orientation, and constraints? The page starts with what students must decide in a mechanics question, then builds a reliable visual decision method: check whether the ideal rigid-body model applies, compare instantaneous velocities, track orientation, and distinguish a fixed point from a fixed axis. It ends by showing why this chapter will mostly use fixed-axis rotation and why the centre of mass is the next useful tool.

## Teaching sequence

### Turn 1 — What can a point-mass model answer?
**Purpose:** Make the model choice concrete before defining terms.

**Build:** Ask the student to compare a sliding book with a turning book. A point-mass description can track overall position, but loses shape, orientation, and different motions of different parts. Introduce an extended body as a system of particles. Define an ideal rigid body by constant distances between every pair of its particles under forces. Clarify that real bodies deform; negligible deformation makes the approximation useful for wheels, tops, steel beams, molecules, and planets. Static two-panel sketch: undeformed ideal beam with fixed AB distance; slightly bent real beam.

**Source:** Chapter opening: extended bodies/systems of particles, ideal rigidity, no real perfectly rigid body, negligible deformation, examples.

### Turn 2 — First exam decision: translation, rotation, or both?
**Purpose:** Establish tests that distinguish the three motions.

**Build:** Use the Creative's three-tab “Same body, three motions” explorer. Student predicts before reveal. In slide mode, show a block sliding down an incline without turning: every point has the same instantaneous velocity and the marked body's orientation is unchanged. In fixed-axis spin mode, points away from the axis move on circles; points need not share the same velocity. In roll mode, the cylinder translates while turning, so it is not pure translation. Add a decision prompt: “Are all point velocities equal at this instant? Does the body's orientation change?”

**Source:** Figs. 6.1, 6.2, 6.3; pure translation definition; rolling as translation plus rotation; Figs. 6.6(a,b) preview.

### Turn 3 — Read the velocity arrows in rolling
**Purpose:** Target the common trap that a rolling body merely slides.

**Build:** Stay in the rolling tab. Animate the cylinder and show centre, top, and contact point. Show the translational and rotational contributions and their resultants at one instant, with the Creative's stated ground-frame labels. In ideal rolling without slipping, the contact point's instantaneous velocity relative to the ground is zero. Ask which pair of points shares velocity; make clear that different points generally have different velocity vectors. Do not introduce a numerical speed-radius law in this section; label it for later study.

**Source:** Fig. 6.2 and its no-slip contact-point observation; rolling is not pure translation.

### Turn 4 — What does rotation about a fixed axis require?
**Purpose:** Convert “spinning” into geometry that can be recognised from a diagram.

**Build:** Use the Creative's “Circle paths around an axis” lab. Show several marked particles at different perpendicular distances from a stationary axis. Their circular paths lie in planes perpendicular to that axis, with each circle centre on the axis; the circles may be in different planes. A particle on the axis has (r=0) and remains stationary. Include a small side-view inset so students do not mistake perspective ellipses for the actual paths.

**Source:** Fig. 6.4; circular paths, perpendicular planes, centres on axis, radii as perpendicular distances, stationary axial point.

### Turn 5 — Fixed point does not mean fixed axis
**Purpose:** Prevent overgeneralising the fixed-axis model.

**Build:** Predict-and-reveal comparison: ceiling fan/potter's wheel with a fixed axis; spinning top with fixed tip while its axis sweeps a cone (precession); oscillating fan with fixed pivot O and sidewise-moving axis. State that the top is assumed not to slip from place to place. Ask whether fixing one point fixes a whole line. Conclude that the chapter mainly studies the simpler fixed-axis case.

**Source:** Figs. 6.3(a,b), 6.5(a,b); fixed line versus one fixed point, precession, oscillating axis, chapter's fixed-axis scope.

### Turn 6 — Apply the classification and set up the next section
**Purpose:** Make the student choose a model under exam-style wording and connect to the chapter route.

**Build:** Use Fig. 6.6 to compare the same body on the same translational trajectory: pure translation preserves the orientation of OP, so α₁=α₂=α₃ and point velocities match at each instant; combined translation and rotation changes orientation and point velocities generally differ. Include a compact decision flowchart: (1) Is the body constrained? (2) Is an axis fixed, or just one point? (3) Do all particles share instantaneous velocity? (4) Does orientation change? End with the chapter roadmap: the centre of mass will describe the translational motion of an extended system; later sections develop rotation. Ask a retrieval question with feedback.

**Source:** Figs. 6.6(a,b), orientation angle relation, general motion classifications, chapter-opening motivation for centre of mass and rotational motion.

## Coverage table

| Source idea, equation, example, or figure | Turn |
|---|---:|
| Particle model hides shape/orientation; extended bodies as systems of particles | 1 |
| Ideal rigid body: distances between all particle pairs unchanged, even under forces | 1 |
| Real bodies deform; negligible deformation approximation; wheels, tops, steel beams, molecules, planets | 1 |
| Fig. 6.1: block slides down incline; all particles have equal instantaneous velocity | 2 |
| Pure translation definition; orientation unchanged | 2, 6 |
| Fig. 6.2: rolling cylinder has unequal point velocities; no-slip contact point instantaneously at rest | 2, 3 |
| Fig. 6.3(a,b): ceiling fan and potter's wheel; fixed-axis rotation | 2, 5 |
| Fig. 6.4: each particle traces a circle in a perpendicular plane, circle centre on axis; radius is perpendicular distance; axial point stationary | 4 |
| Fig. 6.5(a): top does not translate; tip fixed; axis precesses around vertical, sweeping a cone | 5 |
| Fig. 6.5(b): fan pivot O fixed while axis oscillates sidewise | 5 |
| General rotation can have one fixed point rather than a fixed line; fixed-axis case is this chapter's focus | 5 |
| Fig. 6.6(a): pure translation trajectories; equal velocities; unchanged OP orientation | 2, 6 |
| Fig. 6.6(b): translation plus rotation; point velocities differ and orientation may change | 2, 6 |
| α₁=α₂=α₃ in pure translation | 6 |
| Unconstrained body: pure translation or translation plus rotation; constrained body: rotation; axis may be fixed or move | 5, 6 |
| Chapter opening: why CM and rotational motion are needed; route into section 6.2 | 1, 6 |

The appended chapter summary, dimensions/units table, Points to Ponder, and exercises in `source/6.00-intro.md` belong at their relevant later destinations per `chapter_plan.md`; section 6.1 should introduce the roadmap without front-loading those later derivations.

## Worked examples

No numerical worked example is required by the Section 6.1 source. Use three short classification questions, each with a worked reasoning chain (observation → criterion → conclusion):

| Level | Prompt | Move or trap targeted |
|---|---|---|
| Core | A block slides down an incline without turning. Compare the instantaneous velocities of two marked points. | A curved trajectory does not prevent pure translation; all particles share the same velocity at that instant. |
| NEET | A wheel rolls without slipping. Which point is instantaneously at rest relative to the ground, and why? | Contact-point cancellation; state the no-slip and frame assumptions. |
| JEE extension | A top's tip is fixed while its axis changes direction. Is it fixed-axis rotation? | Do not confuse a fixed point with a fixed line; classify as rotation with a moving axis. |

Keep the JEE extension qualitative; defer angular velocity and quantitative rolling relations to later sections.

## Exemplar problems

None are assigned to Section 6.1 in `exemplar/map.md`. The three classification prompts above are original retrieval/worked questions, not Exemplar problems.

## Tables and flowcharts

- **Motion comparison table:** pure translation, fixed-axis rotation, translation plus rotation; compare instantaneous point velocities, orientation, and representative example. Note that “generally different” is the safe description for rotational/combined motion; special points can share velocities.
- **Decision flowchart:** identify fixed constraints, test whether a whole axis or only a point is fixed, compare point velocities, then use orientation change to separate translation from combined motion.
- **Fixed point/fixed axis table:** ceiling fan versus top versus oscillating fan; compare what stays fixed and whether the axis direction changes.

## Risks and safeguards

- **Rigid means perfectly unbendable in reality:** Call it an ideal model and explicitly note real deformation and the negligible-deformation condition.
- **Translation means straight-line travel:** Say “same instantaneous velocity for all particles”; the object's path may curve while it translates.
- **Rolling contact point is always at rest:** Qualify as instantaneous, relative to the ground, and only for rolling without slipping.
- **All points in fixed-axis rotation trace one circle in one plane:** State that each particle has its own circle, possibly in a different plane, each perpendicular to the axis.
- **A fixed point fixes the axis:** Contrast the fixed tip/pivot with the moving axis in the top and oscillating fan.
- **Every point in a rotating body moves:** Include the (r=0) axial point, which stays stationary.
- **Fixed-axis rotation and rotation about a fixed point are identical:** Present fixed-axis rotation as the simpler special case used for most chapter work; note the top/fan examples as more general cases.
- **Too much later-section material:** Keep the chapter roadmap brief; do not teach angular-velocity formulas, centre-of-mass equations, or quantitative rolling relations here.
