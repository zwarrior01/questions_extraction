# Section 6.3 plan — Motion of centre of mass

## Teaching route

Use eight turns. The central question is how a collection whose particles move differently can still have a simple, predictable translational motion. Start with the surprising exploding-projectile picture, derive the weighted velocity and acceleration in separate turns, then account for particle forces and the whole-system boundary. Use the first live simulation to reveal the internal-force cancellation and the second to test Fig. 6.12 numerically. Finish with original, clearly labelled practice and retrieval before saving.

There are no NCERT worked numerical examples and no Exemplar problems assigned to section 6.3. Do not borrow another section's assignments. The opening prompt still names the Exemplar PDF for figure inspection if a problem is assigned or otherwise included; here none is included. Do not invent a connection between the source figure and an Exemplar figure.

## Complete source coverage

| Source idea, equation, example or figure | Prompt(s) | Teaching requirement |
|---|---:|---|
| Eq. 6.7: \(M\mathbf R=\sum_i m_i\mathbf r_i=m_1\mathbf r_1+\cdots+m_n\mathbf r_n\) | 1, 3 | Re-establish the mass-weighted position relation as the starting point for motion; define total mass and position vectors. |
| First differentiation; constant particle masses | 2, 3 | Show the full derivative line term by term and explain that fixed masses are constants in time differentiation. State fixed system membership. |
| Eq. 6.8: \(M\mathbf V=\sum_i m_i\mathbf v_i\) | 2, 3, 7 | Define \(\mathbf v_i=d\mathbf r_i/dt\), \(\mathbf V=d\mathbf R/dt\); interpret as total momentum and mass-weighted velocity, not an unweighted mean of speeds. |
| Second differentiation; constant particle masses | 3, 7 | Show the full derivative line and define each acceleration. |
| Eq. 6.9: \(M\mathbf A=\sum_i m_i\mathbf a_i\) | 3, 4, 7 | Define \(\mathbf a_i=d\mathbf v_i/dt\), \(\mathbf A=d\mathbf V/dt\); distinguish zero CM acceleration from zero CM velocity. |
| Newton's second law for each particle, \(\mathbf F_i=m_i\mathbf a_i\) | 4, 5 | Explain \(\mathbf F_i\) as the vector sum (net force) on particle \(i\), not one selected force. |
| Eq. 6.10: \(M\mathbf A=\mathbf F_1+\cdots+\mathbf F_n\) | 4, 7 | Sum each particle's net force; vectors and system boundary explicit. |
| Internal/external forces and Newton's third law | 4, 5 | Internal forces are between members of the chosen system and cancel pairwise in the complete force sum as equal/opposite pairs; only external forces remain. Do not claim they cannot affect individual motion. |
| Eq. 6.11: \(M\mathbf A=\mathbf F_{ext}\) | 4, 5, 6, 7 | Define \(\mathbf F_{ext}\) as the vector sum of all external forces on all system particles. The system's CM acceleration needs no internal-force details. |
| Effective-particle interpretation and its limits | 5, 7 | For translation, model total mass at the CM with all external resultant force there. This predicts CM translation only; it does not predict orientation, shape, or individual paths. |
| Rigid-body and many-particle applicability; earlier particle treatment | 5 | Cover arbitrary internal motion, rigid pure translation, and rigid translation plus rotation. Explain that earlier single-particle treatment assumed rotation/internal motion absent or negligible; the CM law justifies translational force analysis without that restriction. |
| Fig. 6.12 and exploding projectile | 1, 6, 7 | Draw a real SVG; compare intact and fragment paths. Explain internal burst forces do not change CM acceleration; with gravity as the unchanged external force and the same pre-burst CM state, CM follows the intact parabola. Fragment paths differ. State uniform gravity/no air resistance and finite-duration caveat if using an impulse. |
| NCERT numerical examples / Exemplar assignments | — | None in this section. Mark all devised exercises as original; do not present them as NCERT or Exemplar problems. |

## Live simulation specifications

All sims must be delivered as actual working **LIVE INTERACTIVE SIMULATIONS rendered directly inside the chat**, not code blocks, ASCII or static images. Each has stepped tabs, a live numerical readout panel, 1–2 meaningful sliders, Play/Pause/Reset, a prediction before play, and “Step N” narration tied to the active tab. The rendered geometry, values and narration must derive from one physical state. Labels must remain legible and non-overlapping at 390 px; keep labels at least 12 px and touch targets large. Maintain a continuous animation clock separately from stepped controls.

### Lab A — Particles / whole system force ledger (prompt 4)

- **Purpose:** reveal that internal forces can alter individual accelerations while cancelling in the system force sum and leaving CM acceleration unchanged.
- **Stepped tabs:** `Predict` → `Particles` → `Whole system` → `Compare`. One shared system state drives all tabs.
- **Physical setup:** inertial ground frame; +x right. Two particles in a visible system boundary. Apply signed external force \(E\) to particle 1 only; internal pair is \(-f\) on particle 1 and \(+f\) on particle 2. Gravity and normal may be shown as a balanced vertical pair or omitted with horizontal-only scope stated.
- **Controls:** \(m_1,m_2\in[1,5]\,\mathrm{kg}\) (integer steps), \(f\in[0,10]\,\mathrm N\), signed \(E\in[-10,10]\,\mathrm N\). Play/Pause/Reset. Reset: \(m_1=m_2=2\,\mathrm{kg},f=4\,\mathrm N,E=0\); both initially at rest. Restart after parameter changes or freeze controls during playback.
- **Readouts:** \(F_1=E-f\), \(F_2=f\), \(a_1=(E-f)/m_1\), \(a_2=f/m_2\), \(M=m_1+m_2\), \(\sum_iF_i=E\), \(A=E/M\), all with units and sign/direction. Display particle force arrows distinctly from acceleration arrows. Signed ledger is computed from these same inputs and state.
- **Motion:** exact constant-acceleration particle positions from stated initial conditions over a finite viewing interval. Compute \(R_{CM}\) from the weighted particle positions and compare to the integrated system result; do not animate the CM independently, clamp coordinates, or add unmodelled collisions. Use viewport fitting/panning.
- **Expected behavior:** at fixed \(E\), changing \(f\) changes individual accelerations but not \(A\); at \(E=0\), \(A=0\) while particles may accelerate in opposite directions; changing E's sign reverses CM acceleration. \(A=0\) does not imply CM is at rest.
- **Step narration:** `Particles` derives each net force and acceleration; `Whole system` sums forces and cancels the internal pair; `Compare` checks the weighted CM motion against \(A=E/M\).

### Lab B — Burst / intact projectile (prompt 6)

- **Purpose:** reproduce Fig. 6.12 and verify, rather than impose, the claim that the fragments' weighted CM follows the intact projectile trajectory.
- **Stepped tabs:** `Predict` → `Intact` → `Burst` → `Compare CM`. One state drives both trajectories, fragment markers, computed CM and readouts.
- **Setup:** ground frame, +x right, +y up; launch at \((0,0)\) with \((12,16)\,\mathrm{m/s}\); uniform \(g=9.8\,\mathrm{m/s^2}\) downward, no air resistance. Fragments \(m_1=1\,\mathrm{kg},m_2=3\,\mathrm{kg}\). Intact flight time \(T=32/9.8\,\mathrm s\).
- **Controls:** burst time 20–80% of T in 5% steps; paired horizontal internal impulse magnitude \(J=0\)–12 N s in 1 N s steps. Explain impulse only as force integrated over the brief burst; if comparing velocity immediately across a finite interval, state the approximation that gravity's impulse during that interval is negligible. Play/Pause/Reset and 0–100% flight scrubber; continuous clock separate from slider. Reset to 50% and zero impulse.
- **Physics:** at burst apply \(+J/m_1\) to fragment 1 and \(-J/m_2\) to fragment 2 horizontally. Their vertical velocities remain shared. Both then accelerate under gravity. Compute fragment trajectories and weighted CM from the fragments, and independently compute the intact parabola. Show numerical CM-reference displacement, not a CM marker pinned to the intact curve. Stop at landing before ground contact.
- **Readouts / visuals:** labelled fragment positions and velocities, computed \(\mathbf R_{CM}\), intact reference position, CM-reference difference, external gravity force/resultant and transient equal/opposite internal impulse arrows; distinguish force and impulse. Dashed intact path, separate fragment trails, computed CM trace and clear system boundary. Use a single uniform physical-to-SVG scale and derive all plotted coordinates from it.
- **Expected behavior:** changing burst time or J changes individual fragment paths; computed CM remains on the intact parabola within numeric precision for every scrub/play state. At J=0, the split paths coincide with the intact trajectory. Both fragments land at the intact flight time under this horizontal-impulse setup. Stop before adding contact forces.
- **Step narration:** `Intact` establishes the reference; `Burst` shows internal impulses and separate paths; `Compare CM` tests weighted positions against the independently calculated reference.

## Prompt sequence and handoff

1. **Hook and Eq. 6.7:** required source route, Fig. 6.12 prediction and provisional gravity-only answer; real SVG; define system and masses.
2. **First derivative:** derive Eq. 6.8 one line at a time, signed opposing velocities and heavier-particle weighting.
3. **Second derivative:** derive Eq. 6.9 with complete intermediate line and assumptions; ask what force determines \(\mathbf A\).
4. **Force ledger lab:** Newton's second law, Eq. 6.10, internal/external distinction, third-law cancellation, Eq. 6.11. Include narrow-phone ledger cards with visible totals.
5. **Meaning and method:** CM-as-effective-particle scope/limits, rigid and internal motion, earlier particle methods; comparison tables, a decision flowchart with distinct outcomes and clear branch corridors; one easy fully worked original example.
6. **Projectile lab and Fig. 6.12:** build the computed-CM comparison; explain unchanged external gravity and same CM initial conditions; one prediction and control exploration.
7. **Apply and retrieve:** one partly guided original external-force problem plus one student-tries-then-reveal original velocity-weighting problem; correct misconceptions, recap Eqs. 6.7–6.11 and bridge to total momentum in 6.4 without teaching its full conservation results.
8. **Save:** exact page path, section-only scope, all taught materials/labs retained; KaTeX and phone/vector layout constraints; only row T03 marked done; branch instruction.

Every worked problem uses Given (quantities, symbols, units and implied conditions), To find, a real SVG picture where helpful, Idea and why, numbered single-move steps (equation → substitution with units → simplification), boxed answer with direction/unit, an independent Check, and Common mistake. Distinguish numerical values from physical quantities; do not append redundant units to symbolic sums. Include no fabricated worked-example numbers or unassigned Exemplar problems.

## Mobile and implementation constraints to repeat in prompts

- No ASCII/text-art diagrams. Use actual SVG for pictures, diagrams and any flowchart.
- Keep equations legible at 360 and 390 px: stack long component/derivative lines, split equality chains and reserve equation-tag room; never shrink formulas to force a fit.
- For the signed force ledger, use labelled particle cards or a persistent swipe cue naming hidden columns; keep totals and result visible. Check both simulation tabs and negative external force, unequal masses, and zero/max controls.
- Before saving, check every SVG at 360 px for overlapping/clipped labels, including axis letters near captions. Keep all panel text inside bounds and outside moving geometry. Use KaTeX \(\vec{}\) or bold vectors, never Unicode combining-arrow accents.
- Preserve working tabs, controls, readouts, step narration and prediction prompts in the HTML. Keep continuous animation state independent of range-control rounding; check playback, pause/resume, scrub and reset plus the force-ledger identities and computed projectile CM agreement. Do not claim an unperformed visual/runtime check.
