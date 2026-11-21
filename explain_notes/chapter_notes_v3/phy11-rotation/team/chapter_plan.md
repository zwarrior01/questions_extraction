# Chapter 6 teaching plan: Systems of Particles and Rotational Motion

## The story

A sliding book can be represented by one point; a turning book demands more. Section 6.1 makes that inadequacy visible. Sections 6.2–6.4 rescue the particle model for the motion of the whole system: locate its centre of mass (CM), derive its motion, then recognise conserved total momentum. Section 6.5 supplies the vector language needed to describe turning. Section 6.6 uses it to connect one shared angular velocity to many different particle velocities. Section 6.7 introduces the cause and accounting of rotational change: torque and angular momentum. Section 6.8 asks when both translation and rotation balance. Section 6.9 asks why equally massive bodies respond differently to turning. Section 6.10 describes how rotation evolves; 6.11 explains why, using torque, inertia, work and power. Section 6.12 closes the loop: angular momentum conservation predicts changing spin and exposes the limits of the translation–rotation analogy.

Use the book, door and wheel repeatedly, changing the question rather than introducing unrelated formula exercises. Rolling begins as a motivating picture; coupled rolling calculations belong with the assigned Exemplar problems in 6.11.

## Shared teaching contract

Each section follows confusion → picture → prediction → interactive animated SVG lab → explanation/derivation → application → retrieval question → next question. Include static diagrams, comparison tables for confusable ideas, and decision flowcharts where choices arise. The checklists below are coverage requirements, not the narration order. Teach every source figure's physical message and every worked example; explain symbols, assumptions, units and intermediate steps. Keep the core accessible; label additional JEE methods separately.

Every solution follows [the prompts playbook](playbooks/prompts.md): Given; To find; Picture; Idea and why; numbered Steps; boxed Answer; Check; Common mistake. MCQs explain every option. Use actual Exemplar numbers and inspect/redraw the original figures before authoring their solutions; [the map](exemplar/map.md) determines assignment, not unquestionable correctness.

[6.00-intro](source/6.00-intro.md) accompanies 6.1: introduce its chapter roadmap there, then revisit its summary, dimensions/units table and all eight Points to Ponder at the relevant destinations below. Reconcile the chapter at 6.12, including the energy split \(K=K'+MV^2/2\). Distribute its exercises without losing any: 6.1–6.2, 6.15 → section 6.2; 6.3 → 6.4; 6.4–6.5 → 6.5; 6.6–6.7 → 6.7; 6.8–6.9, 6.16 → 6.8; 6.10, 6.13–6.14 → 6.11; 6.11–6.12, 6.17 → 6.12. Exercise numbers here are NCERT exercises, distinct from Exemplar 7.N.

## Section plans

### 6.1 — Introduction

Source: [6.01](source/6.01.md), plus chapter opening material above.

- [ ] Particle approximation and its limits; extended bodies as systems; ideal rigidity and negligible deformation in real objects.
- [ ] Sliding block, rolling cylinder, fan/potter's wheel; equal instantaneous velocities in translation; circular paths perpendicular to a fixed axis, stationary axial points.
- [ ] Fixed line versus fixed point; top precession and oscillating fan; unchanged/changing orientation in Fig. 6.6; general motion as translation plus rotation. Cover Figs. 6.1–6.6.

**Hard ideas/traps (3):** Translation need not follow a straight path. Rolling points do not share velocity; the contact point is instantaneously stationary only without slipping. The cylinder's central axis translates with it; distinguish this from an axis fixed in the laboratory.

**Lab:** Switch sliding/rolling/spinning and track two labelled points and orientation.

**Exemplar:** None. **Links:** Earlier particle mechanics → this section → [6.2](#62--centre-of-mass), which identifies the point representing translation; revisit shared angular motion in [6.6](#66--angular-and-linear-velocity).

### 6.2 — Centre of mass

Source: [6.02](source/6.02.md).

- [ ] Two-particle weighted mean and equal-mass midpoint; n-particle sums; three-particle centroid special case; Cartesian and vector definitions, total mass and summation notation.
- [ ] CM-origin zero first moment; continuous elements, limiting sums and integrals; homogeneous-body reflection symmetry for rods, rings, discs and spheres.
- [ ] Examples 6.1–6.3: unequal triangle masses, triangular-lamina strip/median argument, three-square L-lamina and unequal-square extension; Figs. 6.7–6.11.

**Hard ideas/traps (3):** CM is a weighted position, not necessarily the geometric centre or inside material. Symmetry requires matching masses, not merely matching outlines. Integrals need the correct mass element and actual remaining mass after removal.

**Lab:** Drag masses/change their values; show CM and individual first moments.

**Exemplar:** 7.1, 7.2, 7.6, 7.7, 7.22, 7.23. **Links:** [6.1](#61--introduction) poses the representative-point question → [6.3](#63--motion-of-centre-of-mass) gives that point dynamics; compare CM/CG in [6.8](#68--equilibrium).

### 6.3 — Motion of centre of mass

Source: [6.03](source/6.03.md).

- [ ] Differentiate the mass-weighted position twice, with constant masses, obtaining CM velocity and acceleration.
- [ ] Apply particle Newton laws; distinguish total particle force from one force; cancel internal action–reaction pairs to derive \(M\mathbf A=\mathbf F_{ext}\).
- [ ] Explain applicability to rigid and internally moving systems; translational interpretation; exploding projectile and unchanged CM parabola, Fig. 6.12.

**Hard ideas/traps (2):** Internal forces can change individual trajectories without changing CM acceleration. Replacing a body by its CM predicts translation, not orientation or internal motion.

**Lab:** Explode a projectile with adjustable internal impulses; overlay the unbroken CM trajectory.

**Exemplar:** None. **Links:** Differentiate [6.2](#62--centre-of-mass) → reinterpret as total momentum in [6.4](#64--linear-momentum-of-a-system); contrast force and torque in [6.7](#67--torque-and-angular-momentum).

### 6.4 — Linear momentum of a system

Source: [6.04](source/6.04.md).

- [ ] Particle momentum/Newton law; vector sum \(\mathbf P=\sum m_i\mathbf v_i=M\mathbf V\); derive \(d\mathbf P/dt=\mathbf F_{ext}\).
- [ ] Zero external resultant implies constant momentum and straight, uniform CM motion; three component conservation equations; constant-total-mass assumption.
- [ ] Radium decay in laboratory/CM frames; back-to-back products in the CM frame; equal-mass binary stars and superposed CM/orbital motion, Figs. 6.13–6.14.

**Hard ideas/traps (2):** Conserved total momentum does not mean each particle's momentum is fixed. A stationary CM is a frame choice; constant CM velocity need not be zero.

**Lab:** Toggle laboratory/CM frames for decay and binary orbits.

**Exemplar:** None. **Links:** [6.3](#63--motion-of-centre-of-mass) supplies the law; [6.5](#65--vector-product) begins the rotational language leading to its angular counterpart in [6.7](#67--torque-and-angular-momentum).

### 6.5 — Vector product

Source: [6.05](source/6.05.md).

- [ ] Dot/cross comparison; magnitude, perpendicular direction, smaller-angle right-hand/screw rules, Fig. 6.15.
- [ ] Anticommutation, distributivity, parallel/self products; cyclic unit-vector products and reversed signs; component expansion and determinant.
- [ ] Axial-vector behaviour under the source's simultaneous coordinate inversion; distinguish inversion from a single mirror reflection. Example 6.4, checking its inconsistent input signs.

**Hard ideas/traps (3):** Reversing factor order reverses direction. Cross-product arrows point perpendicular to the input plane. Equal dimensions/magnitudes do not make dot and cross products interchangeable.

**Lab:** Vary input angle and swap factors; synchronise area, magnitude and normal direction.

**Exemplar:** None. **Links:** Scalar work from earlier mechanics → [6.6](#66--angular-and-linear-velocity)'s velocity cross product → [6.7](#67--torque-and-angular-momentum)'s two moments.

### 6.6 — Angular and linear velocity

Source: [6.06](source/6.06.md).

- [ ] Angular displacement; average/instantaneous angular velocity; common \(\omega\), tangential \(v_i=\omega r_{\perp i}\), stationary axial points; translation/rotation comparison.
- [ ] Right-hand direction; derive \(\mathbf v=\boldsymbol\omega\times\mathbf r\) through \(OP=OC+CP\); fixed-point extension; Figs. 6.16–6.17.
- [ ] Define vector angular acceleration and fixed-axis signed scalar form; distinguish changing magnitude from changing axis direction.

**Hard ideas/traps (3):** Common angular velocity does not mean common linear velocity. Position-vector length differs from perpendicular radius. Angular velocity lies along the axis, not along the particle's tangent; fixed axis allows reversal of its signed component.

**Lab:** Move a tracked point radially/axially and reverse spin; display both velocity vectors.

**Exemplar:** None. **Links:** Apply [6.5](#65--vector-product); prepare [6.7](#67--torque-and-angular-momentum) and [6.9](#69--moment-of-inertia)'s particle-energy sum.

### 6.7 — Torque and angular momentum

Source: [6.07](source/6.07.md).

- [ ] Door hook; \(\boldsymbol\tau=\mathbf r\times\mathbf F\), perpendicular-arm/component forms, zero cases, direction reversals, dimensions and N m versus scalar work.
- [ ] \(\mathbf l=\mathbf r\times\mathbf p\), magnitude/zero cases; product-rule derivation \(d\mathbf l/dt=\boldsymbol\tau\).
- [ ] System vector sums; external/internal torques; central action–reaction condition for cancellation; conservation and its three components; bicycle-rim precession demonstration; Examples 6.5–6.6, Figs. 6.18–6.19.

**Hard ideas/traps (3):** Straight-line motion can carry angular momentum. Lever arm is perpendicular distance to a line, and torque depends on origin. Equal/opposite internal forces need the central-force condition to cancel torque.

**Lab:** Drag force point/direction and origin; show arm, torque and angular-momentum change.

**Exemplar:** 7.3, 7.10, 7.11, 7.12, 7.19. **Links:** [6.4](#64--linear-momentum-of-a-system) and [6.5](#65--vector-product) → [6.8](#68--equilibrium)'s two balances; conservation returns in [6.12](#612--fixed-axis-angular-momentum).

### 6.8 — Equilibrium

Source: [6.08](source/6.08.md).

- [ ] Both resultant conditions; six scalar equations, three for coplanar forces; particle comparison, partial equilibria and origin independence when resultant force vanishes.
- [ ] Couples, bottle/compass illustrations, Example 6.7; lever reaction, principle of moments, oblique forces and mechanical advantage.
- [ ] CG balancing/suspension experiments; uniform-gravity CM comparison and nonuniform-field qualification; Examples 6.8–6.9, bar reactions and ladder friction/resultant; Figs. 6.20–6.27.

**Hard ideas/traps (3):** Zero force and zero torque are independent; equilibrium need not mean rest. Choosing a moment origin removes some unknown torques, not forces. CM concerns mass; CG concerns gravity, with coincidence requiring uniform-field treatment.

**Lab:** Adjustable lever/load/support, reporting force and torque residuals separately.

**Exemplar:** 7.14, 7.17, 7.21. **Links:** Combine [6.3](#63--motion-of-centre-of-mass)/[6.7](#67--torque-and-angular-momentum); [6.9](#69--moment-of-inertia) asks how a nonzero torque changes spin.

### 6.9 — Moment of inertia

Source: [6.09](source/6.09.md).

- [ ] Sum particle kinetic energies using common \(\omega\); derive \(I=\sum m_ir_{\perp i}^2\), \(K=I\omega^2/2\); mass analogy and independence from spin speed.
- [ ] Ring and two-end-mass derivations; all eight body/axis entries of Table 6.1, including diameter axes; Fig. 6.28.
- [ ] Dependence on mass distribution, shape, dimensions and axis position/orientation; radius of gyration, rod/disc examples, dimensions/units and flywheel application.

**Hard ideas/traps (3):** Same mass/radius need not mean same inertia. Squared perpendicular distances matter. Radius of gyration is an equivalent distance, not necessarily a physical radius.

**Lab:** Slide equal masses along a rod and move the axis; compare inertia and energy.

**Exemplar:** 7.5, 7.13, 7.15, 7.27. Teach parallel-axis and planar perpendicular-axis prerequisites as Exemplar extensions, with validity conditions; they are absent from this section's source.

**Links:** [6.6](#66--angular-and-linear-velocity) → [6.10](#610--fixed-axis-kinematics)'s time description → [6.11](#611--fixed-axis-dynamics)'s response law.

### 6.10 — Fixed-axis kinematics

Source: [6.10](source/6.10.md).

- [ ] One degree of freedom; reference direction, initial angle, signed derivatives; Fig. 6.29.
- [ ] Linear/angular comparison and all three constant-acceleration equations, retaining \(\theta-\theta_0\); derive them, including Example 6.10's integration constant.
- [ ] Example 6.11: rpm conversion, angular acceleration and revolutions.

**Hard ideas/traps (2):** Constant-\(\alpha\) equations require that assumption. Graph slope determines direction; angle sign alone does not. Distinguish radians from revolutions throughout.

**Lab:** Linked angle/velocity graphs and rotating marker with adjustable initial conditions/acceleration.

**Exemplar:** 7.4, 7.16. **Links:** [6.6](#66--angular-and-linear-velocity)/[6.9](#69--moment-of-inertia) → [6.11](#611--fixed-axis-dynamics), which determines acceleration.

### 6.11 — Fixed-axis dynamics

Source: [6.11](source/6.11.md).

- [ ] Constraint forces and axial torque projection; force/position components relevant to axial rotation; complete Table 6.2 with assumptions.
- [ ] Derive \(dW=\tau_zd\theta\), summed signed torques, \(P=\tau_z\omega\), and constant-\(I\) work–energy route to \(\tau_z=I\alpha\); Figs. 6.30–6.31.
- [ ] Example 6.12's four flywheel parts and matching work/energy; combine translation, rotation, impulse and friction for assigned rolling problems.

**Hard ideas/traps (3):** Zero axial torque differs from zero torque vector. Constant spin needs no net driving torque despite particle centripetal accelerations. Friction opposes contact slip/tendency, and static friction reaches its limit only at impending slip.

**Lab:** Adjustable torque/inertia/friction with synchronised motion, power and energy readouts.

**Exemplar:** 7.18, 7.20, 7.25, 7.28. **Links:** Unite [6.3](#63--motion-of-centre-of-mass), [6.7](#67--torque-and-angular-momentum), [6.9](#69--moment-of-inertia), [6.10](#610--fixed-axis-kinematics); [6.12](#612--fixed-axis-angular-momentum) generalises beyond constant inertia.

### 6.12 — Fixed-axis angular momentum

Source: [6.12](source/6.12.md).

- [ ] Resolve particle angular momentum using \(OP=OC+CP\); sum axial/perpendicular parts; derive \(L_z=I\omega\), with symmetry cancelling transverse contributions; revisit Table 6.1.
- [ ] Axial law \(d(I\omega)/dt=\tau_z\), constant-inertia reduction; explain the constraint assumptions surrounding the source's transverse-component claim.
- [ ] Zero axial external torque and \(I\omega\) conservation; chair, acrobat, diver/skater/dancer illustrations, Fig. 6.32; chapter synthesis and energy accounting.

**Hard ideas/traps (3):** Full \(\mathbf L\) need not parallel \(\boldsymbol\omega\), even with a fixed axis. Conserved angular momentum permits changing speed and energy. Conservation requires an explicit system and common origin/axis; separate axle torques cannot simply be added as conserved momentum.

**Lab:** Change chair mass radius; show conserved angular momentum, changing speed and energy/work.

**Exemplar:** 7.8, 7.9, 7.24, 7.26. **Links:** Close [6.7](#67--torque-and-angular-momentum)/[6.9](#69--moment-of-inertia)/[6.11](#611--fixed-axis-dynamics); return to [6.1](#61--introduction)'s extended-body question with separate CM and rotational accounts.

## Shared visual language

| Quantity | Colour | Drawing convention |
|---|---|---|
| Force, including weight/reactions/friction | Vermilion `#C2410C` | Solid arrow at application point; label each force |
| Linear velocity | Blue `#1D4ED8` | Tangential arrow; CM velocity labelled V |
| Torque | Purple `#7E22CE` | Axial vector plus labelled curved sense cue |
| Angular momentum | Teal `#0F766E` | Axial/component arrows labelled L, Lz, L⊥ |

Use charcoal axes/position vectors, pale neutral bodies and dashed grey construction lines. Angular velocity uses blue with an explicit ω label; angular acceleration uses a labelled dashed blue arrow. Never encode meaning by colour alone. Keep vector scales stated; do not silently share a scale between unlike quantities.

Default planar axes: +x right, +y up, +z out of page; show ⊙/⊗ with text legends. In 3D show a right-handed triad and viewing direction. Positive rotation follows the right-hand rule; anticlockwise is positive viewed from +z toward the origin. Preserve original problem axes and explain departures from defaults.

Draw coordinate axes thin and solid with arrowheads; rotation axes thicker dash-dot and labelled. A physical pivot is an outlined circle on a hatched triangular support; an origin alone is a cross, CM a filled dot marked C/CM. Distinguish pivot, origin and CM even when coincident. Mark perpendicular radii/lever arms with dashed lines and right-angle squares; extend force lines lightly. Curved arrows show rotational sense, not the direction of an axial vector.

All pages: self-contained HTML, KaTeX vectors, responsive SVG viewBoxes, 390 px readability, labels at least 12 px without overlap; stacked comparisons on phones. Labs have labelled controls, units, reset, pause/play and a useful paused state. Use the same legend, symbols and object identities throughout.

## Accuracy gates for authoring

Retain coverage while explicitly resolving supplied inconsistencies: Example 6.4 changes the sign of bz between question and solution; 6.8's zero cross product alone does not prove a zero first moment, and gravity-free space has no unique CG; 6.11 needs OP=OC+CP and signed torque components. Fixed-axis kinematics alone does not guarantee constant transverse angular momentum: qualify 6.12's claim for its assumed torque model.

Independently check map 7.17's geometry/regimes, 7.18's contact-slip directions, 7.25's CM/friction direction and 7.26's alleged conservation across distinct fixed axles. Keep assignments; correct explanations using consistent diagrams and laws. These checks prevent known contradictions from propagating into pages.
