# Creative direction — Section 6.04: Linear momentum of a system

## Hardest ideas

1. **A system's momentum is a vector sum, not a statement about every particle.** Internal forces can change individual momenta and make trajectories complicated while the total remains fixed if the external resultant is zero. Students often incorrectly infer that each particle's momentum is conserved.
2. **The centre-of-mass (CM) frame is a viewpoint, not the system's required state.** A CM at rest in that frame has constant, possibly nonzero velocity in the laboratory frame. The same decay or binary-star motion therefore looks different in the two frames, while the internal arrangement is consistent.
3. **Connecting the vector sum to the CM law and external force.** Students may treat (\mathbf P=M\mathbf V) as a scalar shortcut or confuse internal forces with the external resultant. Make the vector equality visible, then show its time derivative under the source's constant-total-mass assumption.

## Option 1 — Linked two-frame motion lab (top pick)

One responsive SVG lab with two tabs: **Radium decay** and **Equal-mass binary stars**. Within either tab, show laboratory and CM views side by side on wide screens and vertically stacked at phone width. A shared frame toggle switches between **Lab frame** and **CM frame**; a time slider scrubs a paused animation. Play/pause and reset buttons are thumb-sized.

### Radium decay scene

- Draw a heavy parent nucleus before decay and two products after it: a heavier radon nucleus and a lighter alpha particle. Keep the parent, radon and alpha identities and colour coding consistent in both views.
- Controls: time (t\) from before decay through the products' separation; initial CM speed (V_{CM}\) from 0 to 3 relative units; alpha momentum fraction (q\) from 0.2 to 0.8. Show radon momentum as the opposite vector with magnitude (q/(1-q)\) times alpha momentum, so the total product momentum is zero in the CM frame. The visual masses and relative speeds must be chosen consistently with those momentum arrows; describe (q\) as a schematic adjustable share, not a numerical model of actual nuclide masses.
- In CM view, place the CM crosshair fixed at the origin and send products back-to-back. In lab view, translate both product paths with the same CM drift so the CM follows the original parent path. Use a clear trail and a persistent CM marker.
- Live labels: (\mathbf P_{CM}=0\) (CM frame), (\mathbf P_{lab}=M\mathbf V_{CM}\), and “external force negligible; total momentum unchanged.” Include a short vector ledger for (\mathbf p_{Rn}+\mathbf p_{\alpha}=\mathbf P\), with arrows drawn tip-to-tail or as a labelled vector sum, never as unlabelled scalar lengths.
- Student should notice: individual product momenta change relative to the parent and point in opposite directions in the CM frame, yet the CM has unchanged motion; in the lab both products inherit the same drift.
- Predict-then-reveal question: “In the CM frame, which way does the radon move when the alpha goes right? What changes when you switch to the lab frame?”

### Binary-star scene

- Draw two equal-mass stars on diametrically opposite positions in circular orbits about a marked CM. Animate orbital phase continuously. In CM view the CM stays at rest and the stars orbit opposite one another. In lab view add a shared straight, uniform CM drift to both trajectories; show their combined paths as translated versions of the orbit.
- Controls: orbital phase via a time scrubber, CM drift speed (V_{CM}\) from 0 to 3 relative units, and lab/CM frame toggle. Play/pause and reset. Keep equal-mass stars exactly opposite across the diameter; the CM marker is the midpoint at every phase.
- Live labels: “equal masses,” “diametrically opposite,” (\mathbf P=M\mathbf V_{CM}\). Show the total momentum arrow separately from the orbital velocity arrows, with a legend distinguishing them.
- Student should notice: each star's path in the lab combines straight CM translation and circular motion about CM; each star can change velocity while the system CM keeps uniform motion. For equal masses, the star momenta relative to CM are opposite and cancel.
- Question: “If you increase the CM drift while keeping the orbit unchanged, which features of each star's lab path change, and which do not?”

This single lab shows both source examples and makes frame dependence tangible. Use the decay tab first to foreground conservation; use the binary tab to make translation plus motion about CM visible.

## Option 2 — Momentum ledger to system law (supporting visual)

Use a step-through derivation with a small, adjustable two-particle line diagram above a vector ledger. Let the particles have labelled (m_1,m_2\) and independently adjustable signed (v_{1x},v_{2x}\); controls should be easy to touch and display values with units. The diagram's arrows and displayed equations must use the same state.

1. Show (\mathbf p_i=m_i\mathbf v_i\) as a colour-matched arrow for each particle.
2. Reveal the vector sum (\mathbf P=\sum_i\mathbf p_i=\sum_i m_i\mathbf v_i\), keeping arrows distinct from the running total.
3. Group the mass-weighted velocity sum using the CM velocity definition and show (\mathbf P=M\mathbf V\), where (M=\sum_i m_i\). Label (\mathbf V\) explicitly as CM velocity.
4. Tap to differentiate with constant total mass: (d\mathbf P/dt=M\,d\mathbf V/dt=M\mathbf A_{CM}\). Then connect the previous section's CM result to (d\mathbf P/dt=\mathbf F_{ext}\), Newton's second law for the system.
5. Toggle external resultant **zero / nonzero**. Zero holds (\mathbf P\) and (\mathbf V_{CM}\) constant while allowing opposite internal momentum arrows to change; nonzero changes the total arrow in the direction of the external resultant. For zero resultant, display (P_x=c_1, P_y=c_2, P_z=c_3\) as three component statements, not three separate vector laws.

The ledger should always show signed vector contributions and their sum, following the weighted-system pattern in the creative playbook. Ask: “The particles' arrows changed after the toggle. What evidence in the ledger tells you whether total momentum was conserved?”

## Phone notes

- Design for a 390 px viewport with labels at least 12 px, touch targets at least 44 px, and a single-column stack for the two frame views. Keep the frame toggle and play/pause visible without horizontal scrolling.
- Reserve separate caption/label bands outside the complete swept path envelope. At phone width, do not place explanatory text over paths or put labels on top of moving products/stars. Check slider values and all arrowheads at 390 px.
- Keep momentum arrows, velocity arrows, and the CM marker visually distinct with a compact persistent legend. Use KaTeX-rendered vectors; do not use Unicode combining arrows. Avoid wide tables; use stacked view cards and a compact vector ledger.
- Preserve a genuinely paused state and use a continuous animation clock independent of slider step values. The toolkit flags animations whose physical state is driven by unrelated controls; linked motion must remain consistent when scrubbed.

## Top picks

1. **Option 1, linked two-frame lab:** best demonstration of both Fig. 6.13 and Fig. 6.14 and the section's central insight that CM translation and motion about CM can be separated. The frame toggle answers “why does the same event look different?” directly.
2. **Option 2, momentum ledger derivation:** makes the system vector sum, (\mathbf P=M\mathbf V\), and external-force law auditable from shared inputs. It directly counters the misconception that particle momenta must each stay fixed.
