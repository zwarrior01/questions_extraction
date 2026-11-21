# Designer A proposal — Section 6.1: Introduction

## Story spine

**When is tracking one point enough to describe a moving object, and what is hidden when the object turns?** Begin with the familiar success of the particle model, then expose its blind spot with a rolling book or cylinder: its parts do not move alike and its orientation changes. Build the language of extended systems and ideal rigidity, distinguish translation, rotation and their combination from visible motion, and finish by showing what “rotation about an axis” means and why a fixed point need not mean a fixed axis. Preview the chapter's route from centre of mass to rotational dynamics.

## Teaching sequence

1. **The point model works—until it doesn’t.** Ask whether a sliding book can be tracked by one point, then what that point misses when the book tumbles. Explain particle as ideal point mass and extended body as a system of particles; motivate the inadequacy of the particle model for size and orientation. Introduce the chapter roadmap: centre of mass and system motion; vector product; angular velocity; torque and angular momentum; equilibrium; moment of inertia; fixed-axis kinematics, dynamics and angular momentum. **Source:** chapter opening and first paragraphs of 6.1.

2. **What does “rigid” promise?** Use the Creative’s marked-points beam visual (static if needed): move/turn the ideal body while pairwise distances stay fixed, then show a real body bending slightly under force. Explain that no real body is perfectly rigid; negligible deformation makes the model useful for wheels, tops, steel beams, molecules and planets. **Source:** ideal definition and examples of useful approximation.

3. **Compare sliding, spinning and rolling.** Use the Creative’s “Same body, three motions” interactive SVG, tabs slide/spin/roll. In slide, matched point velocities and unchanged orientation; in spin, points travel around an axle; in roll, show translation plus rotation and distinct instantaneous point velocities. State carefully: for ideal rolling without slipping, the contact point is instantaneously at rest relative to the ground. Avoid deriving speed relations here. **Source:** Figs. 6.1–6.3 and the rolling discussion; pure translation definition.

4. **See the circles hidden in rotation.** Use the Creative’s circle-path SVG: fixed axis, particles at different perpendicular distances, circular paths in perpendicular planes whose centres lie on the axis; show that the circles can be in different planes and that an axial point with (r=0) stays stationary. Tie to ceiling fan and potter’s wheel. **Source:** Figs. 6.3–6.4 and fixed-axis geometry.

5. **A fixed point is not always a fixed axis.** Compare fixed ceiling-fan axle with a spinning top whose non-slipping tip remains fixed while its axis precesses around the vertical, and an oscillating fan pivot O whose blades rotate while the axis swings horizontally. Use Creative’s predict-and-reveal if practical. Emphasise that in these cases a point, not a line, is fixed; chapter mainly treats fixed-axis rotation. **Source:** Fig. 6.5(a,b) and accompanying explanation.

6. **Use orientation as the diagnostic; combine the motions.** Rebuild Fig. 6.6 with same body and same translational trajectory: pure translation keeps OP’s orientation, α₁=α₂=α₃, and gives O and P the same instantaneous velocity; translation plus rotation changes orientation and gives them different velocities. Resolve the opening rolling puzzle: rolling is translation plus rotation. Close with the chapter’s organising idea: an unpivoted rigid body translates or translates and rotates; a constrained body rotates, with fixed or moving axis. Ask what point can represent the translation—bridge to 6.2’s centre of mass. **Source:** Fig. 6.6 and section recapitulation.

## Coverage table

| Source idea, equation, example or figure | Turn |
|---|---:|
| Earlier particle model: point mass with no size; used to describe finite bodies; where inadequate | 1 |
| Extended body is a system of particles; study whole-system motion; CM is key concept to come | 1, 6 |
| Ideal rigid body: all pairwise particle distances unchanged; real bodies deform; negligible deformation approximation | 2 |
| Useful rigid approximations: wheels, tops, steel beams, molecules, planets; ignore warping, bending, vibration where negligible | 2 |
| Fig. 6.1: block sliding down incline, points share instantaneous velocity | 3 |
| Pure translation: all particles have same velocity at any instant | 3, 6 |
| Fig. 6.2: rolling cylinder’s points have different velocities; contact point zero if no slip | 3 |
| Fig. 6.3(a,b): ceiling fan and potter’s wheel; axis examples | 3–5 |
| Fixed-axis rotation definition; every particle traces circle in a plane perpendicular to axis, circle centre on axis | 4 |
| Fig. 6.4: two points, radii (r_1,r_2), possibly different perpendicular planes; axial (P_3) has (r=0) and is stationary | 4 |
| Fig. 6.5(a): top tip/contact O fixed under no-slip assumption; axis precesses, sweeps cone around vertical | 5 |
| Fig. 6.5(b): fan pivot O fixed; rotating blades’ axis oscillates sidewise in horizontal plane | 5 |
| Fixed point versus fixed line; chapter focuses mostly on fixed-axis rotation | 5–6 |
| Fig. 6.6(a): pure translation, trajectories (Tr_1,Tr_2), positions O₁–O₃/P₁–P₃, equal instantaneous velocities, orientation unchanged | 6 |
| Fig. 6.6(b): same translational trajectory with rotation, velocities differ, orientation angles may differ | 6 |
| Orientation relation (alpha_1=alpha_2=alpha_3) in pure translation | 6 |
| General recapitulation: unpivoted body pure translation or translation+rotation; pivoted/constrained body rotation; axis may be fixed or moving | 6 |
| Rolling cylinder is translation plus fixed-axis rotation | 3, 6 |
| Chapter roadmap listed in 6.00 intro | 1 |

## Worked examples (conceptual ladder)

There are no worked numerical examples in the source or assigned Exemplar problems. Use three short prediction questions after concepts are built:

- **Easy:** A book slides down a plane without turning. Do two marked points have the same velocity? Target: pure-translation definition; prevent confusing different positions with different velocities.
- **NEET:** A cylinder rolls without slipping. Is it in pure translation, and what is the contact point’s instantaneous velocity relative to the ground? Target: mixed motion and no-slip qualification; prevent saying every wheel point shares the centre’s velocity.
- **JEE extension (labelled):** A top’s tip stays fixed while its axis sweeps a cone. Is its axis fixed? Target: distinguish fixed point from fixed line and identify precession; prevent treating all rotation as fixed-axis rotation.

## Exemplar problems

None are assigned to Section 6.1 in `exemplar/map.md`; do not import problems assigned to later sections.

## Tables and flowcharts

- **Comparison table:** pure translation / fixed-axis rotation / translation plus rotation; compare whether body position changes, orientation changes, whether velocities of points match, and a source example. Qualify “generally” for rotation/mixed motion.
- **Decision flowchart:** Is orientation changing? If no and all point velocities agree, pure translation. If turning about a stationary line, fixed-axis rotation. If position and orientation both change, translation plus rotation. If only a point is fixed while the axis direction changes, rotation about a moving axis (the top/fan cases).

## Risks and safeguards

- **“Rigid” means indestructible.** State that it is an ideal model; real bodies deform, and the approximation is about negligible deformation for the question at hand.
- **Translation means straight-line travel.** Define it by shared instantaneous velocity and unchanged orientation; the trajectory may curve.
- **Rolling means translation only.** Contrast point velocities in the same snapshot; qualify zero contact velocity by ideal no-slip rolling and the ground frame.
- **Every point in rotation follows the same circle/plane.** Make clear that each path plane is perpendicular to the common axis, but different points can have different centres and different planes.
- **The axis and a fixed point are interchangeable.** Show the top/fan pivot staying put while the axis changes direction; contrast with a ceiling fan’s fixed line.
- **Overloading an introduction with later formulas.** Keep CM, cross product, angular velocity and torque as a roadmap only; defer their definitions/derivations to their sections. No numerical rolling speed relation in 6.1.
