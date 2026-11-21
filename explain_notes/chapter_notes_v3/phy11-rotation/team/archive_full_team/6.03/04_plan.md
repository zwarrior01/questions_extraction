# Lead plan — Section 6.03: Motion of centre of mass

## Decision and rationale

Merge A's narrated burst → weighted motion → particle forces → system law story with B's boundary-first problem-solving method. Use eight prompts including the save turn. Keep both differentiations core and unhurried; label impulse-based transfer as extra JEE depth.

From A retain the unequal-mass internal-force example, separate first and second differentiations, the effective-particle comparison and the explicit justification of earlier chapters' particle treatment. From B take the boundary-first decision flowchart, live force ledger and concrete signed-velocity burst problem. Use the Creative's linked force-balance lab as the main experiment and its projectile scene as the source application.

Resolve the critiques' opening disagreement by asking for a prediction, then stating the provisional gravity-only result without its full explanation. Return after the force derivation with an experiment and fresh retrieval rather than another reveal. Retain Eq. 6.8 explicitly, not just a jump from position to acceleration. Adopt A's critique of B's impulse wording: gravity supplies external impulse during a finite burst; unchanged CM velocity across the explosion requires an ideal instantaneous burst or negligible external impulse approximation.

## Teaching route and complete source coverage

| Prompt | Teaching move | Source coverage |
|---|---|---|
| 1 | Source reading; burst prediction; weighted position | Fig. 6.12 preview; expanded and summed Eq. 6.7; M=sum m_i; position vectors; constant particle masses |
| 2 | First derivative only, term by term | Complete differentiated line; Eq. 6.8; v_i=dr_i/dt, V=dR/dt; mass-weighted vector velocity |
| 3 | Second derivative only, term by term | Complete differentiated line; Eq. 6.9; a_i=dv_i/dt, A=dV/dt; repeat constant-mass assumption |
| 4 | Animated particle/system force-accounting lab | Particle Newton laws; F_i is net force; Eq. 6.10; external/internal split; third-law cancellation across different particles; Eq. 6.11; no internal-force details needed for CM acceleration |
| 5 | Effective-particle model and boundary-first method | All-mass/all-external-forces-at-CM interpretation for translation; arbitrary internal motions; rigid pure translation or translation plus rotation; earlier particle-model justification; predictive limits; tables, flowchart and core practice |
| 6 | Quantitative projectile lab | Fig. 6.12; internal explosion forces; unchanged total gravity Mg; unchanged CM parabola, differing fragment paths; gravity-only/no-air assumptions |
| 7 | Numerical extension and retrieval | Weighted-velocity check; short-burst qualification; source recap; bridge to 6.4 without its full conservation lesson |
| 8 | Assemble, verify and save | Section-only scope, exact HTML and queue paths, designated branch |

The source contains no worked numerical examples, and exemplar/map.md assigns no Exemplar problems to 6.03. Do not borrow another section's assignments or label original practice as NCERT/Exemplar. Prompt 1 nevertheless includes the owner's required Exemplar PDF instruction for figure inspection if Exemplar material is used. Source-routing, assignment and queue instructions remain outside student prose.

## Main lab: particle forces versus whole system

Use Two particles/System tabs sharing one physical state and a visible boundary around both particles. In an inertial ground frame, +x points right. Mass sliders m1,m2: 1–5 kg, step 1; internal magnitude f: 0–10 N, step 1; signed external force E: −10 to +10 N, step 1. Apply E to particle 1 only; internal forces are −f on 1 and +f on 2. This resolves the proposals' ambiguous external-force allocation. Show F1=E−f, F2=f, a1=(E−f)/m1, a2=f/m2, M=m1+m2, A=E/M, with units and arrow directions. Internal forces change particle accelerations but cancel only in the complete system sum.

Animate exact constant-acceleration motion from stated initial conditions for a finite viewing interval. Compute CM from weighted particle positions and compare with the analytic system result; never move CM independently or clamp coordinates to the screen. Restart when physical parameters change, or freeze controls during a run. Fit/pan the viewport and avoid unmodelled collisions/contact. Reset to m1=m2=2 kg, E=0, f=4 N, both initially at rest. Include play/pause/reset, vector ledger and Previous/Next derivation steps from 6.7 to 6.11 with step count. Distinguish zero CM acceleration from zero CM velocity.

## Fig. 6.12 lab: fragments scatter, CM stays on track

Use two unequal fragments m1=1 kg, m2=3 kg. Ground-frame launch position (0,0), velocity (12,16) m/s; g=9.8 m/s² downward; no air resistance. Reference flight time T=32/9.8 s. Explosion time: 20–80% of T, step 5%; horizontal paired internal impulse magnitude J: 0–12 N s, step 1. At burst add +J/m1 and −J/m2 to horizontal velocities. Both fragments retain the same vertical velocity and subsequently accelerate under the same g.

Compute fragment trajectories, compute their weighted CM, and independently compute the intact reference trajectory; show the numerical CM-reference difference. Never simply attach a CM marker to the reference curve. Provide labelled fragment trails, dashed intact path, separate CM trace, an all-fragment boundary, gravity arrows and brief opposite internal impulse arrows. Include play/pause/reset and a 0–100% launch-to-landing scrubber. Use a continuous clock separate from the stepped slider, restart after parameter changes, and fit all fragment/label positions with a uniform coordinate scale. Because impulses are horizontal, both landing times equal the intact flight time. Stop at landing before introducing ground-contact forces and explain that scope. Omit the Creative's optional gravity toggle to keep the lab focused on the source. Define impulse only as needed for the construction; formal conservation belongs to 6.4.

## Practice and teaching tools

Every worked solution: Given (symbols, units, implications), To find, real SVG Picture, Idea (why this law and why the tempting alternative fails), numbered Steps (equation → substitution with units → simplification), boxed Answer with units/direction, Check, Common mistake. No ASCII/text-art diagrams.

1. **Easy, original:** masses 1 kg and 3 kg on a frictionless horizontal surface push apart through a massless internal mechanism; internal forces −4 N and +4 N, no external horizontal resultant. Find a1=−4 m/s², a2=4/3 m/s², Ax=0. Gravity and normal cancel vertically; do not silently add a massive cart to the system.
2. **NEET-style, original:** total mass 2 kg, external resultant 6 N right, internal pair magnitude 10 N. Find A=3 m/s² right and sum m_i a_i=6 N right. Individual accelerations require particle masses and force allocation; do not add 10 N to the resultant.
3. **Extra JEE, original:** 2 kg projectile at apex moving 10 m/s east bursts into two 1 kg fragments moving 30 m/s east and 10 m/s west immediately afterwards. Ground frame and negligible external impulse over the ideal burst. Weighted V_CM=10 m/s east; thereafter A=g down. Explain why apex acceleration is not zero and why the CM law alone does not determine individual fragment velocities.

Tables compare particle/system equations, included forces and predictions, and internal/external forces relative to the chosen boundary. The real SVG flowchart defines the system first, distinguishes CM and individual-particle targets, then routes to the appropriate force selection and equation through separate connector corridors. Retrieval includes doubled internal force at fixed external resultant, nonzero CM velocity when A=0, changed boundaries and unknown orientation/internal paths. Retain Eq. 6.8 in the compact core recap.

## Quality and handoff

Teaching turns provide runnable HTML/SVG lab code blocks for Preview and real SVG for every picture. Final HTML retains all teaching and both working labs. KaTeX renders every formula; vectors use bold letters or KaTeX arrows, never U+20D7. Define quantities and units before substitution; do not multiply symbolic quantity sums by a redundant unit.

At 390 px use labels at least 12 rendered pixels, controls at least 44 px, stacked sliders and scrolling table wrappers where needed. Reserve text bands outside complete moving envelopes and check text against its own panels as well as the viewBox. Trace every flowchart branch. Keep floating-point animation time outside stepped inputs; check actual visible progress at 60/120 Hz, pause/resume/scrub/reset, unequal masses, zero/max controls and reversed E. Verify force ledgers, weighted-CM identities and impulse cancellation. Report verification limits honestly.

Save only this section's teaching from its opening marker onward to explain_notes/chapter_notes_v3/phy11-rotation/6.03-motion-of-centre-of-mass.html. Mark only row id T03 done in explain_notes/chapter_notes_v3/queue.csv after completion. Commit page and queue to chatgpt/explain-notes only; never main or a PR. This planning task changes only sections/6.03/04_plan.md and sections/6.03/prompts.json.
