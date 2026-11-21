# Designer A proposal — 6.04 Linear momentum of a system

## Story spine

When a nucleus breaks apart or two stars orbit, every particle can change velocity and follow a complicated path. How can the whole system still move simply? Follow the momentum arrows for the particles, add them as vectors, and discover that the sum is the system's total mass times its centre-of-mass velocity. Then ask what an external force can change, and watch the same event from the laboratory and centre-of-mass viewpoints.

## Teaching sequence

1. **A breakup seems to spoil the original motion.** Recall particle momentum and Newton's second law, \(\mathbf p=m\mathbf v\) and \(\mathbf F=d\mathbf p/dt\). Set up the radium decay picture: internal forces rearrange the particles while external forces are negligible. Source: Eqs. (6.12)–(6.13), decay setup, Fig. 6.13(a).
2. **What does “momentum of the system” mean?** Build a vector-sum ledger for \(n\) particles: \(\mathbf P=\sum_i\mathbf p_i=\sum_i m_i\mathbf v_i\) (Eq. 6.14). Animate opposite particle momentum arrows changing while preserving their sum. Emphasize that it is the total that can be conserved; individual momenta need not be. Source: definition preceding Eq. (6.14).
3. **The sum has a familiar whole-system form.** Group the mass-weighted velocities using the CM velocity definition from 6.2/6.3 and total mass \(M=\sum_i m_i\), deriving the vector identity \(\mathbf P=M\mathbf V\) (Eq. 6.15). Label \(\mathbf V\) as CM velocity. Source: comparison with Eq. (6.8), Eq. (6.15).
4. **What changes the total?** Differentiate Eq. (6.15) with respect to time. State constant total mass assumption; obtain \(d\mathbf P/dt=M d\mathbf V/dt=M\mathbf A_{CM}\) (6.16), then connect to the system CM law \(d\mathbf P/dt=\mathbf F_{ext}\) (6.17). Explain internal-force pairs do not enter the net external resultant. Source: Eqs. (6.16)–(6.17); Newton's second law extended to a system.
5. **Zero external resultant: what stays fixed?** Let the student predict before toggling the lab to zero external force. Reveal \(d\mathbf P/dt=0\Rightarrow\mathbf P=\text{constant}\) (6.18a), hence constant CM velocity. Explain the CM travels uniformly in a straight line like a free particle although particles may take complicated trajectories. Source: Eq. (6.18a) and its interpretation.
6. **The same conservation law in components.** Unpack vector constancy as \(P_x=c_1, P_y=c_2, P_z=c_3\) (6.18b). A 3D component control/ledger shows each component separately constant; connect the three constants back to one vector statement. Source: Eq. (6.18b), component definitions.
7. **Change viewpoint, not event.** Use the Creative's linked two-frame SVG lab (decay tab, then binary-star tab). Compare lab and CM frames: decay products fly back-to-back with CM at rest in the CM frame; in the lab their CM follows the parent's original path. Then equal-mass binary stars remain diametrically opposite and orbit a resting CM in its frame; in the lab, each path combines the CM's straight uniform translation and circular motion about CM. End by asking which motion changes with frame and which relation remains. Source: decay discussion/Fig. 6.13(a,b); binary discussion/Fig. 6.14(a,b); utility of separating CM and relative motion.

## Coverage table

| Source item | Turn |
|---|---:|
| Particle momentum definition \(\mathbf p=m\mathbf v\), Eq. 6.12 | 1 |
| Single-particle Newton law \(\mathbf F=d\mathbf p/dt\), Eq. 6.13 | 1 |
| (n)-particle system, masses and velocities; particles may interact and have external forces | 1–2 |
| Total momentum is vector sum; mass-velocity expansion, Eq. 6.14 | 2 |
| \(\mathbf P=M\mathbf V\), total mass times CM velocity, Eq. 6.15 | 3 |
| Differentiate with time, \(d\mathbf P/dt=M d\mathbf V/dt=M\mathbf A\), Eq. 6.16 | 4 |
| System law \(d\mathbf P/dt=\mathbf F_{ext}\), Eq. 6.17 | 4 |
| Zero total external force implies \(d\mathbf P/dt=0\), constant \(\mathbf P\), Eq. 6.18a | 5 |
| Constant total mass assumption; therefore constant \(\mathbf V\) when external resultant is zero | 4–5 |
| Internal forces can cause complicated individual paths while CM has uniform straight-line motion | 5 |
| Three scalar constants \(P_x=c_1,P_y=c_2,P_z=c_3\), Eq. 6.18b | 6 |
| Fig. 6.13(a): radium decay, radon + alpha; negligible external force, CM follows parent path in lab | 1, 7 |
| Fig. 6.13(b): CM frame; products fly back-to-back; CM remains at rest | 7 |
| CM frame is a useful viewpoint for system problems | 7 |
| Fig. 6.14(a): equal-mass binary stars, complicated trajectories, translating CM | 7 |
| Fig. 6.14(b): opposite stars orbit circularly about stationary CM | 7 |
| Lab trajectories combine CM translation and motion about CM; usefulness of separating these motions | 7 |

## Worked examples

- **Easy — two-particle momentum ledger.** Given masses and signed 1D velocities, calculate \(p_1,p_2,P\) and verify \(P=MV_{CM}\). Trap: dropping the sign of a velocity or adding momentum magnitudes as scalars.
- **NEET — internal change vs conservation.** A two-particle system has a stated before/after momentum ledger and negligible external impulse; find the missing velocity or total momentum. Trap: asserting each particle's momentum is unchanged. Use signs and show total vector equality.
- **JEE extension — component-wise impulse.** Apply a specified net external force over an interval in 2D/3D and find the change in system momentum and CM velocity by components. Mark as extension beyond this source's direct zero-force examples; trap: conserving components along directions with nonzero external force.

## Exemplar problems

None are assigned to 6.04 in `exemplar/map.md`. Do not import Exemplar questions assigned to other sections.

## Tables and flowcharts

- **Comparison table: particle vs system.** Object, momentum expression, relevant force, what may change, conserved condition. This separates single-particle Eq. 6.13 from system Eq. 6.17.
- **Frame comparison table:** same decay/binary event in lab and CM frames; CM velocity, total momentum, particle paths, what stays unchanged.
- **Decision flowchart:** “Is the resultant external force zero?” Yes → (\mathbf P) constant and CM velocity constant; no → use \(d\mathbf P/dt=\mathbf F_{ext}\) and integrate/resolve by components. Each branch terminates in a distinct outcome; do not imply individual momenta are conserved.

## Risks

- **Vector sum mistaken for scalar sum:** draw arrows and retain signs/components; calculate a cancellation example before writing magnitudes.
- **Total conservation mistaken for each particle's conservation:** animate changing internal arrows alongside a fixed total arrow.
- **CM frame mistaken for a physical halt:** label frame choice explicitly and compare one event in lab and CM views; in the lab \(\mathbf V_{CM}\) may be nonzero.
- **Internal and external forces conflated:** colour the system boundary; show interactions inside it and the net external resultant outside it.
- **Mass differentiation omission:** state that this chapter assumes constant total mass before moving (M) outside the derivative.
- **Binary stars generalized beyond source:** source's illustrated stars have equal masses; state the opposite-position relation for equal masses, and avoid implying unequal masses orbit at equal radii.
- **Visual drift breaks consistency:** linked lab must derive the shared translation from one CM velocity and retain the same physical state in both frames, with momentum arrows distinguished from velocity arrows and labels clear at phone width.
