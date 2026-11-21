# Designer B proposal — Section 6.03: Motion of centre of mass

## Story spine

**Exam question:** A system contains many particles, perhaps flying apart or rotating internally. What single equation lets us find the acceleration of its centre of mass without solving every particle's motion? The page builds that equation from the mass-weighted position, differentiates it twice (stating the constant-mass assumption), sums each particle's full Newton-law force, cancels internal action–reaction pairs, and applies the result to the exploding projectile. The student then practises selecting the system boundary and external resultant before calculating.

**Core route for a student who needs the essentials:** (1) (M\mathbf R=\sum_i m_i\mathbf r_i\); (2) differentiate twice for (M\mathbf A=\sum_i m_i\mathbf a_i\); (3) replace (m_i\mathbf a_i) by each particle's net force; (4) internal forces cancel in pairs, leaving (M\mathbf A=\mathbf F_{ext}\); (5) solve the CM translation as a single mass under the external resultant. JEE extension: resolve vector components and use superposition/impulse reasoning to compare the CM trajectory before and after a brief internal explosion. The derivation itself is core, not an optional extension.

## Teaching sequence

### Turn 1 — Which motion can the exam ask us to predict?
- **Purpose:** Set the practical challenge and elicit a prediction before revealing the rule.
- **Build:** Show a schematic projectile just before a mid-air burst. Ask what can still be predicted about the *centre of mass* even though fragment paths change. Use a real SVG illustration, not text art. Invite a prediction and explain that the page will derive the shortcut.
- **Source ideas:** A system can have internal motion; a CM is useful for describing its translation; Fig. 6.12's scenario introduced as a puzzle.

### Turn 2 — Turn positions into CM velocity and acceleration
- **Purpose:** Make the mathematical bridge from Section 6.2 exam-usable.
- **Explain/build:** Start from Eq. 6.7, (M\mathbf R=\sum_i m_i\mathbf r_i\). Differentiate term by term. State (M=\sum_i m_i), and that each mass is constant in time; hence (M\mathbf V=\sum_i m_i\mathbf v_i\) (Eq. 6.8), with (\mathbf V=d\mathbf R/dt\), (\mathbf v_i=d\mathbf r_i/dt\). Differentiate again to obtain (M\mathbf A=\sum_i m_i\mathbf a_i\) (Eq. 6.9), with (\mathbf A=d\mathbf V/dt\), (\mathbf a_i=d\mathbf v_i/dt\). Point out these are vector equations. A short reveal/tap sequence is enough; the main interactive lab comes next.
- **Source ideas:** Eqs. 6.7–6.9 and all derivative definitions; constant particle masses assumption.

### Turn 3 — Predict, then test what internal force changes
- **Purpose:** Separate particle motion from system motion and make cancellation visible.
- **Build:** Use the Creative's top-pick **linked force-balance lab**, fully following its specification: two-particle/System views, internal-force slider, signed external-force slider, mass sliders, derivation steps, live vector ledger and play/reset. Ask the embedded prediction: if internal force increases while external resultant stays zero, which outputs change? Feedback must explain that individual accelerations can change while the net ledger and CM acceleration do not.
- **Explain:** Each \(\mathbf F_i\) in (m_i\mathbf a_i=\mathbf F_i) is the vector sum of *all* forces on particle (i), not one selected force. Sum the particle equations to get Eq. 6.10, (M\mathbf A=\mathbf F_1+\cdots+\mathbf F_n). Internal forces occur as equal-and-opposite pairs by Newton's third law, so their vector sum is zero; only the external forces remain, Eq. 6.11, (M\mathbf A=\mathbf F_{ext}). A cancellation of the sum does not mean internal forces vanish or particles stop accelerating.
- **Source ideas:** Newton's second law per particle; Eqs. 6.10–6.11; vector cancellation; external/internal force distinction; internal forces unnecessary for predicting CM motion.

### Turn 4 — Convert the law into a repeatable solution method
- **Purpose:** Teach the exam workflow and address system-boundary errors.
- **Explain/build:** Present a decision flowchart: “What motion is asked?” → CM translation / individual particle motion. For CM translation: define the system → list forces from outside it → add them as vectors → use (M\mathbf A=\mathbf F_{ext}) → requested quantity (acceleration / force / qualitative path). For particle motion, the CM equation alone is insufficient; use that particle's net force. Distinct branch outcomes and separate connector corridors. Work an easy numerical example (below) with the full required solution format.
- **Source ideas:** Eq. 6.11 interpretation and the need for external forces only; limits of what CM law predicts.

### Turn 5 — Does the shortcut work for a rigid body and during an explosion?
- **Purpose:** Broaden the law's scope and resolve the opening prediction.
- **Build:** Animate the Creative's projectile-explosion scene as specified. Show the intact reference parabola and CM trace, the fragment spread, system boundary, gravity as external force, and equal/opposite internal impulse cues at the burst. Explain idealisation: air resistance neglected; gravity is the unchanged external force. The CM remains on the same parabola; fragment paths do not. Clarify the CM law also holds for systems with arbitrary internal motion and for rigid bodies translating alone or translating and rotating. It predicts translation only, not orientation or internal paths. Solve the NEET-style projectile example (below).
- **Source ideas:** General applicability regardless of system type/motion; rigid-body cases; translational component of extended-body motion; Figure 6.12 and all its stated force reasoning.

### Turn 6 — Timed retrieval and JEE transfer
- **Purpose:** Retrieve the method and practise a harder vector/system-boundary variation.
- **Build:** Give one JEE-style multi-particle scenario (below), ask for an independent setup before solution reveal, then provide full steps and a one-minute retrieval set: identify (\mathbf F_{ext}), decide whether internal forces affect CM acceleration, and state what the CM model cannot determine. Finish by linking Eq. 6.8 to Section 6.4: total momentum is (M\mathbf V).
- **Source ideas:** Consolidates Eqs. 6.8 and 6.11, internal/external distinction, CM-as-translational-model limits. Momentum interpretation is a brief bridge, not a derivation of Section 6.4.

## Coverage table

| Source item | Turn(s) | Treatment |
|---|---:|---|
| Eq. 6.7: (M\mathbf R=\sum_i m_i\mathbf r_i=m_1\mathbf r_1+\cdots+m_n\mathbf r_n) | 2 | Starting point; unpack summation as individual mass-position terms. |
| Differentiate Eq. 6.7; masses (m_i) constant | 2 | Show term-by-term derivative and explicitly state the assumption. |
| Eq. 6.8: (M\mathbf V=\sum_i m_i\mathbf v_i) | 2, 6 | Derive and define velocities; retrieve/bridge to total momentum. |
| (\mathbf v_i=d\mathbf r_i/dt), (\mathbf V=d\mathbf R/dt) | 2 | Label all quantities as vectors and define them at first use. |
| Differentiate Eq. 6.8 | 2 | Show second differentiation, using constant masses. |
| Eq. 6.9: (M\mathbf A=\sum_i m_i\mathbf a_i) | 2, 3 | Derive, then use as the force-summing launch point. |
| (\mathbf a_i=d\mathbf v_i/dt), (\mathbf A=d\mathbf V/dt) | 2 | Define explicitly. |
| Particle Newton laws (\mathbf F_i=m_i\mathbf a_i) | 3 | Emphasise \(\mathbf F_i\) is the net vector force on particle i. |
| Eq. 6.10: (M\mathbf A=\mathbf F_1+\cdots+\mathbf F_n) | 3 | Derive by summing all particle equations. |
| Internal and external force contributions; third-law pairs cancel | 3 | Animate vector addition and explain cancellation does not erase individual effects. |
| Eq. 6.11: (M\mathbf A=\mathbf F_{ext}) | 3–5 | Derive, apply, interpret as net external resultant on the system. |
| CM moves as though all mass is concentrated at CM and external forces applied there | 4–5 | State as a translational-equivalence model, with a labelled point-mass SVG. |
| Internal-force details not needed for CM motion | 3–4 | State the scope and test via slider. |
| Applies to systems with arbitrary internal motions and rigid bodies, translating or rotating | 5 | Explicitly include all cases from source. |
| Extended body's translational component represented at CM | 5 | Explain as translation-only description, not complete body motion. |
| Fig. 6.12: projectile bursts; internal explosion forces; gravity remains external; CM follows the same parabola | 1, 5 | Recreated, animated and explained with system boundary and matched trajectories. |

The source gives no independent worked numerical examples and includes no NCERT Exemplar assignments for 6.03.

## Worked examples (new practice examples, not NCERT examples)

All solutions use **Given → To find → Picture → Idea (including why a tempting alternative fails) → numbered equation/substitution steps with units → boxed Answer → Check → Common mistake**. Use vector arrows or bold letters, never Unicode combining arrows.

### Easy — two-particle acceleration from external force
- **Prompt:** Two particles of masses 2 kg and 3 kg interact. Their system experiences a net external force of 10 N east. Find the CM acceleration. (No need to know the interaction force magnitude.)
- **Target move:** Sum mass, identify external resultant, use Eq. 6.11: (A=10\,\mathrm N/(5\,\mathrm{kg})=2\,\mathrm{m\,s^{-2}}) east.
- **Trap:** Adding the internal interaction to the external force, or treating the 10 N as force on each mass.

### NEET — force from a required CM acceleration
- **Prompt:** A 4 kg system must have CM acceleration (3\,\mathrm{m\,s^{-2}}) north. During a brief event, internal forces between its parts are large. What net external force is required? What would change if those internal forces doubled but the external resultant stayed fixed?
- **Target move:** (\mathbf F_{ext}=M\mathbf A=12\,\mathrm N) north; with unchanged external resultant, CM acceleration stays (3\,\mathrm{m\,s^{-2}}), though particle accelerations may change.
- **Trap:** Large internal forces being mistaken for a large net force on the system, or assuming they cannot affect the particles.

### JEE extension — asymmetric burst at the apex
- **Prompt:** A 2 kg projectile reaches its trajectory apex with velocity \(10\,\mathrm{m\,s^{-1}}\) east and bursts into two 1 kg fragments. Immediately after the burst, their velocities are \(30\,\mathrm{m\,s^{-1}}\) east and \(10\,\mathrm{m\,s^{-1}}\) west. Neglect air resistance. Find the CM velocity immediately after the burst and its subsequent acceleration.
- **Target move:** The brief internal burst cannot change total momentum. Verify \(\mathbf V=[(1\,\mathrm{kg})(30\,\mathrm{m\,s^{-1}})+(1\,\mathrm{kg})(-10\,\mathrm{m\,s^{-1}})]/(2\,\mathrm{kg})=10\,\mathrm{m\,s^{-1}}\) east, matching the pre-burst velocity. Thereafter \(\mathbf A=\mathbf g\) downward, so the CM continues on the original projectile parabola.
- **Trap:** Assuming fragment velocities must each match the original projectile velocity, or claiming each fragment keeps following the original parabola. Internal forces can redistribute momentum between parts; only CM motion is fixed by external forces.

## Exemplar problems

No Exemplar problems are assigned to Section 6.03 in `exemplar/map.md`; the proposal should not import problems assigned to other sections. Use the three original practice examples above, clearly labelled as original and not as NCERT examples.

## Tables and flowcharts

- **Comparison table: particle vs system equation.** Rows: object whose motion is asked; force to include; equation; what it can predict. Contrast (m_i\mathbf a_i=\mathbf F_i\) (all forces on one particle) with (M\mathbf A=\mathbf F_{ext}\) (external resultant on the whole system).
- **Comparison table: internal vs external.** Who exerts it relative to chosen boundary; whether it appears in the system resultant; whether it may alter individual particle motion; example in projectile burst.
- **Method flowchart:** identify target (CM or individual particle) → choose boundary → list external forces and vector-sum → apply Eq. 6.11 if CM / particle Newton law if individual → check direction and units. Every branch ends in its own distinct action/outcome; route connectors through reserved corridors.

## Risks and prevention

- **“Internal forces do nothing.”** Say they can strongly change individual motion; only their net contribution to the whole-system equation cancels. Make slider outputs visibly separate particle arrows from CM acceleration.
- **Action–reaction pairs cancel on one particle.** They act on different particles; cancellation occurs only after summing forces over the complete system. Keep the system boundary visible in the lab.
- **“External” means gravity only.** It means exerted by something outside the selected system. Explicitly choose the boundary and count all outside forces; use gravity-only only for the projectile example's stated assumptions.
- **Treating vector cancellation as scalar subtraction.** Draw directions and retain signs/components in the ledger; examples include a component calculation.
- **Thinking the CM represents every part's path or orientation.** Repeat that Eq. 6.11 predicts translation only; the explosion scene shows fragments diverging while CM follows the reference path.
- **Differentiation silently assumes constant masses.** State the source's assumption before differentiating and do not generalise the result to variable-mass systems here.
- **Unstated frame or sign convention in projectile velocities.** Specify an inertial ground/laboratory frame, axes, and signed components before calculation.
- **Phone layout obscures force labels or equations.** Keep SVG viewBox compact and responsive, use labels at least 12 px, reserve a text band outside the animation envelope, and check all rendered bounds and flowchart routes at 390 px.
