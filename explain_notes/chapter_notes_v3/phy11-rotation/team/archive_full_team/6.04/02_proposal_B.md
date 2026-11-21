# Section 6.04 — Designer B proposal

## Story spine

**Exam question:** when particles inside a system change direction or break apart, what quantity can we still predict for the whole system? Start with the single-particle laws a student already knows, build a vector momentum ledger for all particles, compress that ledger to the centre of mass (CM), and then decide when the total stays fixed. Use decay and binary-star examples to make the conservation law work across both laboratory and CM frames. The recurring warning is that a conserved system total does not freeze each particle's momentum.

## Teaching sequence

### Turn 1 — What does a system momentum question ask?

- **Purpose:** Establish momentum as a vector quantity and distinguish particle momentum from system momentum.
- **Build:** Begin with two skaters pushing apart: their individual momenta change, but ask what the combined vector total does. Draw an SVG with two labelled particles, velocity arrows, and colour-matched momentum arrows. Recall \(\mathbf p=m\mathbf v\) (6.12) and \(\mathbf F=d\mathbf p/dt\) (6.13); emphasize common reference frame and vector direction.
- **Source coverage:** Single-particle momentum and Newton's second law; motivating interacting system.

### Turn 2 — Add the arrows, then identify the CM shortcut

- **Purpose:** Get the system definition right before using a shortcut.
- **Build:** Use the Creative's **momentum ledger to system law** lab, Option 2. For \(n\) particles reveal \(\mathbf P=\sum_i\mathbf p_i=\sum_i m_i\mathbf v_i\) (6.14), define \(M=\sum_i m_i\), then group the mass-weighted velocities using the CM velocity definition to obtain \(\mathbf P=M\mathbf V\) (6.15). Explain that this equality is vector-valued and applies with constant total mass.
- **Source coverage:** System definition as vector sum; expanded sum; comparison with the CM relation.

### Turn 3 — Which force changes the system total?

- **Purpose:** Derive and interpret Newton's second law for the system.
- **Build:** Differentiate (6.15) for constant \(M\): \(d\mathbf P/dt=M\,d\mathbf V/dt=M\mathbf A\) (6.16). Connect to the CM equation from 6.3 to obtain \(d\mathbf P/dt=\mathbf F_{\rm ext}\) (6.17). In the lab toggle the external resultant between zero and nonzero while individual internal arrows move. State that internal forces may change each particle's momentum; the system law is governed by the net external force.
- **Source coverage:** Equations 6.16–6.17; extended Newton second law; constant-mass assumption.

### Turn 4 — Decide whether momentum is conserved

- **Purpose:** Turn the law into a reliable exam method and clarify components.
- **Build:** A compact flowchart: choose system and frame → identify all external forces → find their vector resultant → if zero, conserve \(\mathbf P\); if nonzero, use \(\Delta\mathbf P=\int\mathbf F_{\rm ext}dt\) (label this impulse form as a useful extension of 6.17) rather than assuming conservation. Under zero resultant show \(d\mathbf P/dt=0\Rightarrow\mathbf P=\text{constant}\) (6.18a), hence constant CM velocity. Expand into \(P_x=c_1, P_y=c_2, P_z=c_3\) (6.18b), and show a 2D problem conserves each component separately. Explicitly distinguish “CM velocity constant” from “CM at rest.”
- **Source coverage:** 6.18a and 6.18b, three scalar component equations, uniform straight-line CM motion, fixed total mass.

### Turn 5 — Apply it to a decay in two frames

- **Purpose:** Solve a classic conservation problem and make frame dependence concrete.
- **Build:** Use the Creative's **linked two-frame motion lab**, Radium decay tab. Before revealing, ask what directions the products must travel if the parent was at rest. Work a numerical split using chosen product masses and parent initially at rest: \(m_{Rn}\mathbf v_{Rn}+m_\alpha\mathbf v_\alpha=0\), so product momenta are equal and opposite, while speeds differ inversely with mass. Then switch to a moving parent: total product momentum equals the parent's initial momentum; both share CM drift in the lab, while they fly back-to-back in the CM frame. Use schematic masses/velocities and label external forces negligible; do not imply q represents actual nuclide mass data.
- **Source coverage:** Radium → radon + alpha, internal cause and negligible external force, same total momentum before/after, Fig. 6.13(a,b), CM-frame back-to-back motion, convenience of CM frame.

### Turn 6 — Separate orbit from drift: binary stars

- **Purpose:** Generalize the frame idea beyond a one-time explosion.
- **Build:** Use the lab's Binary-star tab with two equal masses on opposite sides of a fixed CM orbit. Toggle between CM and laboratory views and vary shared CM drift. Explain that the equal-mass stars remain diametrically opposite; the CM is stationary only in its own frame and moves uniformly in the lab. In the lab, each trajectory combines straight uniform CM translation with circular motion about CM (Fig. 6.14a,b). Distinguish each star's orbital velocity from the total momentum arrow \(\mathbf P=M\mathbf V\).
- **Source coverage:** Binary stars, equal masses, complicated lab trajectories, circular CM-frame orbits, diametrically opposite positions, Figs. 6.14(a,b), separation of motion into CM motion plus motion about CM.

### Turn 7 — Mixed retrieval and transfer

- **Purpose:** Build a durable problem-solving route and bridge to the next section.
- **Build:** Give a short vector-component question and a “which frame is simpler?” retrieval prompt. End with a comparison table: particle vs system momentum; internal vs external force; lab vs CM frame; zero CM velocity vs constant CM velocity. Point ahead to 6.5's vector product and later angular momentum, noting only that momentum is the translational conserved quantity here.
- **Source coverage:** Consolidation of 6.12–6.18b and both source examples.

## Coverage table

| Source item | Turn(s) |
|---|---|
| Particle momentum \(\mathbf p=m\mathbf v\), Eq. 6.12 | 1 |
| Single-particle Newton law \(\mathbf F=d\mathbf p/dt\), Eq. 6.13 | 1, 3 |
| Interacting \(n\)-particle system, masses and velocities | 1–2 |
| System total is vector sum \(\mathbf P=\sum\mathbf p_i\) | 2 |
| Expanded mass–velocity sum, Eq. 6.14 | 2 |
| CM relation \(\mathbf P=M\mathbf V\), Eq. 6.15 | 2 |
| Derivative \(d\mathbf P/dt=M d\mathbf V/dt=M\mathbf A\), Eq. 6.16 | 3 |
| System Newton law \(d\mathbf P/dt=\mathbf F_{ext}\), Eq. 6.17 | 3–4 |
| Constant total mass assumption | 2–4 |
| Zero external resultant; constant total momentum, Eq. 6.18a | 4–6 |
| \(P_x=c_1, P_y=c_2, P_z=c_3\), Eq. 6.18b and component meanings | 4, 7 |
| CM velocity remains constant when net external force is zero | 4–6 |
| Complex individual trajectories despite fixed total momentum | 1, 3, 6 |
| CM moves uniformly in a straight line like a free particle | 4–6 |
| Radium disintegration, negligible external force, before/after conservation | 5 |
| Fig. 6.13(a): moving parent and shared CM path | 5 |
| Fig. 6.13(b): CM rest frame, products back-to-back | 5 |
| Working in CM frame can simplify system problems | 5–6 |
| Fig. 6.14(a): binary stars and uniformly moving CM | 6 |
| Fig. 6.14(b): CM-rest binary, opposite circular positions | 6 |
| Separate CM translation from motion about CM | 6–7 |

## Worked examples: easy → NEET → JEE

1. **Easy, two-particle momentum ledger.** Given \(m_1=2\,\mathrm{kg}, v_{1x}=3\,\mathrm{m/s}\) and \(m_2=1\,\mathrm{kg}, v_{2x}=-2\,\mathrm{m/s}\), find \(P_x\), total mass, and \(V_{CM,x}\). Compute each signed momentum, add, and verify \(P_x=MV_{CM,x}\). **Trap:** adding speeds or forgetting the negative direction.
2. **NEET, recoil/decay.** A stationary system breaks into two products of masses 3 kg and 1 kg. One moves right at 2 m/s; find the other's velocity. Use zero initial momentum and explain why the lighter product has greater speed. **Trap:** setting velocities equal and opposite instead of momenta.
3. **JEE extension, impulse and components.** A 2D system experiences a constant external force \((6\hat x-8\hat y)\,\mathrm N\) for 0.5 s. Given initial \(\mathbf P=(2\hat x+1\hat y)\,\mathrm{kg\,m/s}\), find final components and CM velocity for \(M=4\,\mathrm{kg}\). Use \(\Delta\mathbf P=\mathbf F_{ext}\Delta t\), state that conservation does not apply during the force, and verify units. **Trap:** conserving momentum despite a nonzero external impulse. Mark impulse theorem as extension, not an NCERT equation newly attributed to the source.

Every eventual solution should follow Given, To find, Picture, Idea/why, numbered Steps, boxed Answer, Check, Common mistake. The second example directly rehearses the source's decay logic; no Exemplar-problem format is needed here.

## Exemplar problems

The section map assigns **none** to 6.04. Do not import another section's Exemplar problem. The chapter-plan exercise allocation sends NCERT Exercise 6.3 to this section; include it as a worked exercise if the Lead's prompt plan preserves chapter exercises, checking the source exercise statement before writing its solution.

## Tables and flowcharts

- **Decision flowchart:** choose system/frame → identify external resultant → zero gives total momentum conservation and constant CM velocity; nonzero gives changing total momentum, so use the force-time change (extension) or integrate the system law. Keep zero/nonzero outcomes in separate terminal boxes.
- **Frame comparison table:** same decay or binary system in lab and CM frames; compare CM motion, product/star motion, and what total momentum is.
- **Confusion table:** particle momentum vs total momentum; internal forces vs external resultant; CM at rest vs CM moving uniformly; velocity arrows vs momentum arrows.

## Risks and safeguards

- **A weak student may conserve each object's momentum separately.** Keep a ledger showing individual entries change while the total remains fixed; explicitly label the system boundary and external forces.
- **Vector cancellation may be mistaken for equal speeds.** Draw arrows and retain signed components; in decay derive equal-opposite momenta before comparing speeds.
- **Students may think “zero external force” means no forces act.** Show internal action-reaction activity and distinguish it from the external resultant.
- **The CM frame may be confused with the lab frame.** Put frame names beside every velocity; show one shared drift added to all positions/velocities when changing from CM to lab.
- **Constant CM velocity may be misread as stationary.** State that rest is a special case; the moving-parent decay and drifting binary lab view demonstrate this.
- **Lab controls could make physically inconsistent visuals.** Tie product speeds to momentum balance and mass, keep binary stars equal-mass and diametrically opposite, use a single linked phase/time state, and preserve a distinct paused/scrub state. Keep labels outside path envelopes on phones.
- **Avoid overclaiming the JEE extension.** Clearly tag impulse form as a direct consequence useful in exams, not one of the listed source equations.
