# Creative direction — Section 6.03: Motion of centre of mass

## The hardest ideas

1. **Why internal forces do not accelerate the centre of mass.** Students often interpret (\mathbf F_i=m_i\mathbf a_i) as only an outside force, or assume that internal forces cannot change anything. The important distinction is that internal forces can change each particle's motion, but their equal-and-opposite pair contributions cancel in the vector sum for the whole system.
2. **What the CM equation does and does not predict.** In the exploding-projectile example the fragments scatter, yet their CM continues on the unbroken projectile's parabola because gravity is unchanged and the explosion forces are internal. The CM model predicts the system's translation; it does not predict the fragments' individual paths, orientation, or internal motion.

## Option 1 — Linked force-balance lab (top pick)

Build one compact, responsive SVG lab with two selectable views, **Two particles** and **System**. Keep a shared state and show the force and acceleration vectors consistently in each view. Use the team palette: force arrows vermilion `#C2410C`, CM velocity blue `#1D4ED8`, charcoal construction marks, pale bodies, and a clearly marked CM dot. Do not rely on colour alone.

### What is on screen

- **Two particles view:** two labelled disks (m_1,m_2), separated horizontally, with a CM marker (C). Draw a force (\mathbf f_{12}) on particle 1 pointing left and (\mathbf f_{21}=-\mathbf f_{12}) on particle 2 pointing right. A separate external-force arrow may be placed on either particle. Beneath them, show the two Newton-law rows (m_1\mathbf a_1=\mathbf F_1) and (m_2\mathbf a_2=\mathbf F_2), then the summed row.
- **System view:** the same two-particle system inside a thin outline. Show the internal arrows as a paired action–reaction set within the boundary, then show only the net external-force arrow on the system and the CM acceleration arrow at (C). Keep the labels outside the transformed/animated envelope.
- A live vector ledger, with each row retaining vector direction: (\mathbf F_1+\mathbf F_2=\mathbf F_{ext}+(\mathbf f_{12}+\mathbf f_{21})=\mathbf F_{ext}), followed by (M\mathbf A=\mathbf F_{ext}). Explain in text that each (\mathbf F_i) is the vector sum of all forces on particle (i), not a single force.
- A tap-through derivation with one step visible at a time: (M\mathbf R=\sum_i m_i\mathbf r_i\) → differentiate, with masses constant, to get (M\mathbf V=\sum_i m_i\mathbf v_i\) → differentiate again to get (M\mathbf A=\sum_i m_i\mathbf a_i\) → use (m_i\mathbf a_i=\mathbf F_i\), pair-cancel internal forces, and obtain (M\mathbf A=\mathbf F_{ext}\). Include Previous/Next buttons and a persistent step count.

### Controls and live changes

- View tabs: **Two particles** / **System**.
- Internal-force slider: magnitude 0–10 N, step 1 N. Keep arrows equal in magnitude and opposite in direction; display their equal magnitudes and opposite signs.
- External-force slider: signed horizontal resultant −10 to +10 N, step 1 N, with zero centred. Show the arrow reversing when the sign changes.
- Mass sliders (m_1,m_2): 1–5 kg, step 1 kg. Recalculate (M=m_1+m_2), the CM location, and (A=F_{ext}/M). Keep the force directions explicit; for the simple numeric acceleration readout use the horizontal component only.
- Pause/play animates the particles and CM only in the **System** view. Keep a separate floating-point animation clock; do not use a step=1 range input as a frame clock. Reset returns to (m_1=m_2=2\,\mathrm{kg}), zero external force, and a visible nonzero internal force.

### What changes; what to notice

Changing the internal-force slider changes the two particle force/acceleration vectors, but not the net force ledger or CM acceleration. Changing the external force changes the CM acceleration. Increasing total mass at fixed external force reduces the CM acceleration. Students should see that equal-and-opposite cancellation is vector addition, and that cancellation of the *sum* does not mean the internal forces or particle accelerations are zero.

**Question while playing:** “If the internal force doubles while the external resultant stays zero, what changes for the particles, and what changes for the CM?”

## Option 2 — Projectile explosion: particles scatter, CM stays on track

Use a second scene in the same visual language, ideally as the closing mode of the linked lab. It directly animates Figure 6.12's message and tests the force law in a memorable case.

### What is on screen

- A projectile follows a parabolic path under gravity. Show a small group of three distinguishable fragments before and after a marked explosion point at mid-flight.
- Draw a dashed reference parabola for the unbroken projectile's path and a solid coloured CM trace. Before the explosion, the projectile and CM share that path. After it, the fragments visibly separate while the CM marker remains on the same parabola.
- Show gravity as a downward external force on the system. At the explosion, show paired internal impulse arrows between fragments, labelled “internal; vector sum zero”. Keep the system boundary around all fragments. Avoid depicting the internal impulses as new external forces.
- Keep the diagram schematic unless consistent numerical projectile parameters are provided; label axes (x) (horizontal) and (y) (vertical), gravity direction, explosion point, each fragment, and CM. Make clear that the example assumes the only external force is gravity and neglects air resistance, as in the source's illustration.

### Controls and live changes

- Play/pause and scrubber from launch to landing; range 0–100%, step 1%. Keep animation time as floating-point state separate from the scrubber control.
- Explosion-time slider: 20–80% of flight, step 5%. Moving it relocates the split point along the path, not the reference trajectory.
- Internal-spread slider: 0–100%, step 10%. At zero the fragments stay together; at higher settings their post-explosion paths diverge more. Define the motion as a schematic internal separation that conserves the fragments' total momentum at the explosion; never alter the CM trace.
- Gravity toggle: **On / Off**. On gives a parabolic CM path; off gives a straight, uniform CM path. This is a what-if consequence of (M\mathbf A=\mathbf F_{ext}\), not an additional source example.
- Reset and a **Show force accounting** reveal button that reveals (M\mathbf A=\mathbf F_{ext}=M\mathbf g\) while gravity is on, and explains why the internal forces do not enter the system resultant.

### What changes; what to notice

Changing explosion time or spread changes fragment positions and paths, but leaves the CM on the same reference path when gravity is unchanged. The gravity toggle changes both the intact reference and CM path consistently. Pause just after the explosion so the spread and unchanged CM are simultaneously visible.

**Question while playing:** “The fragments fly in different directions after the explosion. Which point still follows the original parabola, and what force determines that?”

## Phone and implementation notes

- Design for a 390 px viewport, SVG viewBox around 360–380 units wide, with at least 12 px labels and touch targets at least 44 px high. Stack controls below the SVG; use full-width sliders and wrap or stack tabs.
- Keep every label within the viewBox, and reserve a separate text band below/above the complete particle and vector envelope. Check rendered bounds at phone width, including the longest equation and labels; do not assume SVG text wraps.
- Ensure arrowheads, force signs and paired-force labels remain legible with the largest slider values. Keep a useful paused state and reset on both scenes.
- No relevant toolkit failure forbids these patterns. Apply the toolkit's successful tabbed SVG and phone-tested CM explorer patterns. Avoid the known pitfalls: labels below 12 px, overlapping/clipped labels, an animation clock tied to a step=1 slider, and captions intruding into the full animated shape envelope.

## Top pick

Use **Option 1** as the main lab: it makes the derivation's crucial cancellation visible and separates particle forces from system force while letting the student test mass and external-force effects. Add **Option 2** as its final mode or a short linked scene; the unchanged CM parabola is the strongest concrete application of the same law and directly teaches Figure 6.12. Together they cover the two hard ideas without adding unrelated physics.
