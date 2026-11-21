# Designer A proposal — Section 6.03: Motion of centre of mass

## Story spine

When a firework bursts, its pieces shoot in different directions. Why can we still predict where the *whole* firework's centre of mass goes? Start with a pair of interacting particles: their internal forces change each particle's motion, yet the pair cannot accelerate its own centre of mass. Build that observation into a general law by differentiating the centre-of-mass definition, then account for all forces and see why only the external resultant determines the translation of the system. Return to the bursting projectile: gravity keeps its centre of mass on the original parabola even while the fragments scatter.

## Teaching sequence (7 turns)

1. **A burst that does not bend the whole-system path.** Open on a projectile halfway through a parabolic flight, then show it exploding into fragments. Ask for a prediction before explaining anything. Give the labelled Figure 6.12 message: the CM continues along the parabola the intact projectile would have followed, because gravity is unchanged and explosion forces are internal. State the idealised assumptions (gravity is the only external force; air resistance is neglected). **Source:** Figure 6.12 and its physical interpretation; preview of Eq. 6.11.
2. **What does “the motion of the whole” mean?** Recall the previous section's mass-weighted CM definition and animate two particles with changing positions. Display (M\mathbf R=\sum_i m_i\mathbf r_i=m_1\mathbf r_1+\cdots+m_n\mathbf r_n) (6.7). Pause to ask what is held fixed when differentiating: particle masses. Distinguish total mass (M=\sum_i m_i) from the position vectors. **Source:** Eq. 6.7; constant-mass assumption.
3. **The CM velocity is the mass-weighted velocity.** Move the particles along visible tracks, keep their masses fixed, and differentiate each side of (6.7) term by term. Identify (\mathbf v_i=d\mathbf r_i/dt), (\mathbf V=d\mathbf R/dt), and show both the derivative line and (M\mathbf V=\sum_i m_i\mathbf v_i=m_1\mathbf v_1+\cdots+m_n\mathbf v_n) (6.8). Interpret it as total momentum (=M\mathbf V), while deferring momentum conservation to 6.4. **Source:** full derivative between (6.7) and (6.8), definitions of particle and CM velocities, (6.8).
4. **From velocity to acceleration.** Keep the same particles and take a second derivative, again displaying one differentiated term at a time. Define (\mathbf a_i=d\mathbf v_i/dt), (\mathbf A=d\mathbf V/dt), and derive (M\mathbf A=\sum_i m_i\mathbf a_i) (6.9). Explicitly state that the mass remains constant. **Source:** full derivative between (6.8) and (6.9), definitions of accelerations, (6.9).
5. **The pair forces that cancel.** In the Creative's linked force-balance lab, predict how the CM responds before changing the internal-force slider. Use (\mathbf F_i=m_i\mathbf a_i) for the *resultant force on particle i*, including all forces on it. Sum to get (M\mathbf A=\mathbf F_1+\cdots+\mathbf F_n) (6.10); expand the sum into external forces and internal action–reaction pairs. Show equal-and-opposite internal vectors cancel pairwise, so (M\mathbf A=\mathbf F_{ext}) (6.11). Change internal force at fixed external resultant, then change external force and total mass. Explain why the internal forces still alter individual motions even when their total contribution is zero. **Source:** Newton's second law for particles 1 and 2; (6.10), internal/external distinction and Newton's third law cancellation, (6.11).
6. **The point-particle model, with its boundary.** Use a split-view comparison: the detailed system (possibly a deforming cloud or rotating body) and a single point at its CM carrying total mass (M) and the external resultant. State exactly what this replacement predicts: CM translation, with no knowledge of internal forces needed. It does not give individual trajectories, internal motion, or orientation. Explain that no particular system or motion was assumed: particle collections, rigid bodies in pure translation, and rigid bodies translating while rotating all obey the same CM equation. Connect to how earlier chapters treated extended bodies as single particles, now with justification. **Source:** physical statement following (6.11), independence from internal-force details, scope across system types, translational component of extended-body motion, link to earlier procedure.
7. **Return to the explosion; retrieve the law.** Play the Creative's projectile mode with the unchanged intact-projectile reference path and CM trace, then pause just after the fragments diverge. Ask students to identify (a) the internal forces, (b) the external force, (c) what continues on the reference path, and (d) what the law cannot predict. Close with a retrieval prompt: “If the net external force is zero but internal forces are strong, what can you conclude about CM acceleration, and what can you *not* conclude about the particles?” **Source:** Figure 6.12, gravity as unchanged external force, internal explosion forces, CM trajectory.

## Coverage table

| Source idea, equation, example or figure | Turn |
|---|---:|
| CM definition rewritten as (M\mathbf R=\sum_i m_i\mathbf r_i=m_1\mathbf r_1+\cdots+m_n\mathbf r_n), Eq. 6.7 | 2 |
| Differentiate position relation; masses are assumed constant | 2–3 |
| Particle velocities (\mathbf v_i=d\mathbf r_i/dt); CM velocity (\mathbf V=d\mathbf R/dt) | 3 |
| (M\mathbf V=\sum_i m_i\mathbf v_i), Eq. 6.8 | 3 |
| Differentiate velocity relation | 4 |
| Particle accelerations (\mathbf a_i=d\mathbf v_i/dt); CM acceleration (\mathbf A=d\mathbf V/dt) | 4 |
| (M\mathbf A=\sum_i m_i\mathbf a_i), Eq. 6.9 | 4 |
| (\mathbf F_1=m_1\mathbf a_1), (\mathbf F_2=m_2\mathbf a_2); each (\mathbf F_i) is the vector sum of all forces on that particle | 5 |
| (M\mathbf A=\mathbf F_1+\cdots+\mathbf F_n), Eq. 6.10 | 5 |
| External forces versus internal forces; Newton's third-law pairs cancel in the total | 5 |
| (M\mathbf A=\mathbf F_{ext}), where (\mathbf F_{ext}) is the resultant of all external forces, Eq. 6.11 | 5 |
| CM moves as if all system mass were concentrated at CM and external forces applied there | 6 |
| Internal-force details are not needed to determine CM motion | 5–6 |
| Law applies regardless of system type and internal motion, including rigid-body translation and translation with rotation | 6 |
| Extended body treated as a particle for its translational component; justification of earlier force-analysis procedure | 6 |
| Fig. 6.12: projectile explodes mid-flight; internal explosion forces do not alter CM trajectory; gravity is unchanged, so CM stays on the original parabola | 1, 7 |
| Source worked numerical examples | None supplied in this section; teach with new, clearly labelled applications below. |

## Worked examples: easy → NEET → JEE

Use the playbook's full solution format (Given, To find, Picture, Idea and why, numbered Steps with units, boxed Answer, Check, Common mistake) for every example.

1. **Easy — two particles pushed apart in a frictionless cart.** Let (m_1=1\,\mathrm{kg}), (m_2=3\,\mathrm{kg}); they exert equal and opposite horizontal forces of (4\,\mathrm N) on one another, with no external horizontal force. Find each acceleration and the CM acceleration. This establishes that the particles can accelerate while (A_{CM}=0). **Trap:** declaring each acceleration zero because internal forces cancel for the system.
2. **NEET — external force plus internal action–reaction.** A (2\,\mathrm{kg}) system has a net external force (6\,\mathrm N) rightward; internal forces between parts have magnitude (10\,\mathrm N). Find the CM acceleration, state what can be said about the mass-weighted particle accelerations, and explain why (10\,\mathrm N) is not added to the external resultant. **Trap:** adding internal force magnitudes as if all point the same way or as if they act on the system from outside.
3. **JEE — explosion at an instant during projectile flight.** A projectile of total mass (M) at a known position has velocity (\mathbf V_0) just before an ideal instantaneous explosion. Fragments receive internal impulses whose vector sum is zero; gravity is the only external force. Find the CM velocity immediately after the explosion and describe its subsequent path. Derive from impulse–momentum for the system or integrate (M\mathbf A=M\mathbf g), explicitly identifying the ideal instantaneous-explosion assumption. **Trap:** assigning the velocity of one fragment to the CM, or treating the internal impulse as an external impulse. Keep this extension clearly labelled as an application of (6.11), not a new source claim.

## Exemplar problems

The section map assigns **no NCERT Exemplar problems** to 6.03. Do not import a problem from a later section. The three original examples above provide a staged application route.

## Tables and flowcharts

- **Comparison table: particle view vs system view.** Columns: object considered, forces included, equation, what it predicts. Show (m_i\mathbf a_i=\mathbf F_i) for one particle and (M\mathbf A=\mathbf F_{ext}) for the system. Note that the particle resultant includes both internal and external forces, while internal pairs cancel only after summing over the whole system.
- **Comparison table: internal vs external force.** Compare source of force, whether it acts within/across the chosen system boundary, whether it can change an individual particle's motion, and its contribution to total system resultant. Avoid implying internal forces are unimportant.
- **Flowchart: which force belongs in the CM equation?** First define the system boundary. If a force comes from a body outside it, include it in (\mathbf F_{ext}); if the interaction is between members inside it, retain it in particle equations but cancel the equal-and-opposite pair in the system sum. End at a single outcome (M\mathbf A=\mathbf F_{ext}). Keep the two branch corridors separate and trace each all the way to its labelled outcome.

## Risks and safeguards

- **“Internal forces cancel, so nothing moves.”** Show separate nonzero particle accelerations beside the zero weighted resultant; say cancellation applies to the system sum, not to each particle.
- **Forces mistaken for scalars.** Animate arrows and signed components; insist on vector addition and equal-opposite directions, not adding magnitudes.
- **Misidentifying (\mathbf F_i).** Label it “net force on particle i”; expand it into the actual forces before summing.
- **Differentiation hides an assumption.** Keep each mass beside its term and visibly unchanged; explicitly state that a changing-mass system is outside this derivation's assumption.
- **CM law mistaken for a full description.** The split view and fragment scene show that the law determines CM translation only, not shape, orientation, or individual fragment paths.
- **Confusing force location with resultant.** Phrase the effective point-mass picture as a model for CM translation, not as a claim that external forces physically act at the CM.
- **Explosion animation could violate the law.** Keep the CM trace tied to the intact reference trajectory and build fragment separation from a zero-total internal impulse; use gravity-only assumptions and never depict internal arrows as forces from outside the system.
- **Phone SVG crowding.** Follow the Creative's 390 px layout, stacked controls, 12 px minimum labels and separated text bands; keep equations outside moving envelopes and check every long label against the viewBox.
