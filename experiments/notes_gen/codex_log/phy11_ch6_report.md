# Physics 11 chapter 6 notes: continuation report

Status: **incomplete**. Notes for 6.1, 6.3, 6.4, 6.5, 6.6, 6.9, 6.10 and 6.12 have been authored and pass the structural checker. Sections 6.5 and 6.9 need the calculation-player reviews below. Four topics remain unstarted: 6.2, 6.7, 6.8 and 6.11. The manifest contains only eight notes and must not be treated as a complete chapter.

| Topic | Subtopics authored | Blocks | Textbook figures | Solved examples | Problems / work left |
|---|---:|---:|---:|---:|---|
| 6.1 Introduction | 2 of 2 | 20 | 6 of 6 | 0; none in source | Checker: 0. Browser figure review outstanding. |
| 6.2 Centre of mass | 0 of 2 | 0 | 0 of 5 | 0 of 3 | Not started. Examples 6.1 and 6.3 require linked calculation pictures; 6.2 is a symmetry argument. |
| 6.3 Motion of centre of mass | 2 of 2 | 12 | 1 of 1 | 0; none in source | Checker: 0. Browser figure review outstanding. |
| 6.4 Linear momentum of a system of particles | 1 of 1 | 12 | 2 of 2 | 0; none in source | Checker: 0. Browser figure review outstanding. |
| 6.5 Vector product of two vectors | 1 of 1 | 10 | 1 of 1 | 1 of 1 | Checker: 0. Example 6.4 has a source sign inconsistency; see below. Its scalar-product multiplication and addition need further calculation-player review. Browser review outstanding. |
| 6.6 Angular velocity and its relation with linear velocity | 4 of 4 | 18 | 3 of 3 | 0; none in source | Checker: 0. Browser figure review outstanding. |
| 6.7 Torque and angular momentum | 0 of 5 | 0 | 0 of 2 | 0 of 2 | Not started. |
| 6.8 Equilibrium of a rigid body | 0 of 3 | 0 | 0 of 10 | 0 of 3 | Not started. |
| 6.9 Moment of inertia | 3 of 3 | 18 | 2 of 2 | 0; source has two unnumbered symbolic cases | Checker: 0. The ring and two-mass rod are explained as symbolic calculations rather than played solved examples; review them against the calculation-picture rule and convert or request a suitable tool if needed. Browser review outstanding. |
| 6.10 Kinematics of rotational motion about a fixed axis | 2 of 2 | 12 | 1 of 1 | 1 calculation example (6.11); 6.10 is a symbolic derivation | Checker: 0; rpm conversion picture requested, calculation-player and browser review outstanding. |
| 6.11 Dynamics of rotational motion about a fixed axis | 0 of 3 | 0 | 0 of 3 | 0 of 1 | Not started. |
| 6.12 Angular momentum in case of rotation about a fixed axis | 3 of 3 | 15 | 1 of 1 | 0; none in source | Checker: 0. Source assumption concerning perpendicular torque clarified below. Browser review outstanding. |

The subtopics of 6.3 are Velocity and Acceleration of Centre of Mass and Newton's Second Law for System of Particles. Section 6.4 has Total Linear Momentum and Conservation of Linear Momentum. Section 6.6 has Relation between Linear and Angular Velocity, Pure rotation characterisation, Angular velocity as a vector, and Angular acceleration. Section 6.9 has Moments of Inertia of Regular Bodies, Definition, Physical Significance, and Rotational Kinetic Energy, and Radius of Gyration. Section 6.1 has Rigid Bodies and Extended Systems and What kind of motion can a rigid body have? The exact keys, IDs and names are in the builder modules.

The source subtopic order in 6.9 puts regular bodies before definition and physical significance, while the source prose derives the definition before the regular-body cases. The note follows the required supplied subtopic order and places the definition and kinetic-energy derivation in the first subtopic before the cases; the second subtopic develops their physical interpretation. This decision preserves the prose's teaching order as far as the supplied ordering permits.

Figure totals count source entries with a `book_ref`, including Table 6.1, and exclude optional extras. Figure metadata and parameters were copied from the source dumps. Source files supply `caption` rather than `why`; action captions use their described demonstrations. No new figure defect was established or figure request filed. Interactive and phone-width browser review has not been performed; the earlier session found no browser or Chromium executable.

In 6.5 Example 6.4, the problem gives the second vector with a positive final component, but the printed calculation changes it to negative and computes answers for that changed vector. The note uses the vector as stated in the question, giving scalar product 5 and vector product $-17\hat{\mathbf i}-19\hat{\mathbf j}-5\hat{\mathbf k}$. The worked-example player includes a subtraction picture, but its component multiplications and intermediate addition still need linked pictures. The source for 6.10 prints a translational equation with $x$ rather than $x-x_0$; compare the initial-position convention carefully when authoring. In 6.12 the source infers that perpendicular angular momentum is constant from considering only axial torque. The note makes explicit that vanishing perpendicular torque is required; fixed-axis rotation alone does not guarantee it. The supplied subtopic order puts the torque relation before the expression, so the note develops particle contributions first and the axial torque equation in the second subtopic.

`_chapter.json` lists no skipped chunks. The start of 6.1 contains chapter contents, summary and exercise headings, treated as navigation rather than untagged teaching material. No truncation was identified in the completed sections; the unstarted sections have not all been audited for truncation or untagged material.

Validation after the latest build: `/home/san/projects/questions_extraction/.venv/bin/python experiments/notes_gen/claude_notes/check_chapter.py 947d3c10-b14d-41c0-a23c-59db601bf2be --fix` reported **7 notes, 0 problems**; the keyword check for 6.12 was skipped because name resolution failed. The checker visits existing files only, does not prove coverage or calculation-player compliance, and does not validate the five missing notes. The next session should continue with 6.2, 6.7, 6.8, 6.10 and 6.11, and resolve the 6.5 and 6.9 calculation-player reviews. No model API, database write, shared-code or figure-code change, or git command was used.

Section 6.5 has one subtopic, Definition, Properties, and Right-Hand Rule of Vector Product. Section 6.12 has Torque-angular momentum relation for fixed-axis rotation; Expression for Angular Momentum (L = I w); and 6.12.1 Conservation of angular momentum. The source of 6.12 was read in full; no truncation was identified. No browser or phone review was performed in this continuation.


## Latest continuation: 6.10

Section 6.10 is authored in `t610.py`. Its supplied subtopics, in their exact supplied order, are Kinematic Equations for Constant Angular Acceleration, and Angular Displacement, Velocity and Acceleration about a Fixed Axis. The source prose introduces displacement and rates before the equations; the first supplied subtopic therefore begins with that background before the constant-acceleration equations. The second subtopic carries the linear comparison and numerical example. Example 6.10 integrates a constant and is presented as a derivation. Example 6.11 has a played solution with linked subtraction, equation and scientific-notation pictures. A unit-conversion picture is unavailable and was requested in `FIGURE_REQUESTS.md`. Its calculations and animation still need visual review.

The source prints $v^2=v_0^2+2ax$ alongside a nonzero initial position $x_0$. The note uses $v^2=v_0^2+2a(x-x_0)$ to match the displacement and the rotational equation. This is an explicit correction of the apparent initial-position omission. No truncation was identified in 6.10; its optional extra figure was not placed. The sources for 6.2 and 6.11 were read in this continuation but neither topic was authored.

Latest validation: the prescribed checker with `--fix` reports **8 notes, 0 problems**, but the keyword check for 6.12 was skipped because name resolution failed. The checker only visits existing notes: **6.2, 6.7, 6.8 and 6.11 remain to be written**. The unresolved 6.5 and 6.9 calculation-picture reviews and the browser reviews described above remain outstanding. No browser review was done. No model API, database write, shared-code or figure-code edit, or git command was used.

## Latest continuation: 6.2 and 6.11

Status remains **incomplete**. Ten topic note files now exist: 6.1–6.6, 6.9–6.12. Sections **6.7 and 6.8 remain unstarted**. The newly drafted 6.2 and 6.11 also require the corrections below before they can be considered complete. Do not treat the manifest as a complete chapter.

| Topic | Subtopics | Blocks | Textbook figures | Solved examples | Current status |
|---|---:|---:|---:|---:|---|
| 6.1 Introduction | 2 | 20 | 6/6 | 0 | Checker 0; browser review outstanding. |
| 6.2 Centre of mass | 2 | 23 | 5/5 | 2 played (6.1, 6.3); 6.2 is a symmetry argument | Checker 2 copied-parameter style flags; calculation pictures incomplete; browser review outstanding. |
| 6.3 Motion of centre of mass | 2 | 12 | 1/1 | 0 | Checker 0; browser review outstanding. |
| 6.4 Linear momentum of a system of particles | 1 | 12 | 2/2 | 0 | Checker 0; browser review outstanding. |
| 6.5 Vector product of two vectors | 1 | 10 | 1/1 | 1 | Checker 0; calculation-picture review and source sign discrepancy remain as above. |
| 6.6 Angular velocity and its relation with linear velocity | 4 | 18 | 3/3 | 0 | Checker 0; browser review outstanding. |
| 6.7 Torque and angular momentum | 0/5 | 0 | 0/2 | 0/2 | Not started. |
| 6.8 Equilibrium of a rigid body | 0/3 | 0 | 0/10 | 0/3 | Not started. |
| 6.9 Moment of inertia | 3 | 18 | 2/2 | 0 | Checker 0; symbolic example calculation-player review remains as above. |
| 6.10 Kinematics of rotational motion about a fixed axis | 2 | 12 | 1/1 | 1 | Checker 0; calculation-player and browser review outstanding. |
| 6.11 Dynamics of rotational motion about a fixed axis | 3 | 18 | 3/3 | 1 (6.12) | Checker 13 copied-parameter style flags; calculation-player and browser review outstanding. |
| 6.12 Angular momentum in case of rotation about a fixed axis | 3 | 15 | 1/1 | 0 | Checker 0; browser review outstanding. |

The exact supplied subtopics for 6.2 are Centre of Mass of Two-Particle and N-Particle Systems and Centre of Mass of Continuous Mass Distributions. The exact supplied subtopics for 6.11 are Work, Power, and Energy in Rotational Motion; Components Effective for Fixed-Axis Rotation; and Torque and Angular Acceleration (Tau = I alpha). Their keys and IDs were copied from the source files. The source introduces constraints before work but the supplied 6.11 subtopics place work first; the note follows the supplied subtopic order, while explaining the required geometry before the constraints. The source has the self-referential typo $\mathbf{OP}_1=\mathbf{OC}+\mathbf{OP}_1$; the note uses $\mathbf{OP}_1=\mathbf{OC}+\mathbf{CP}_1$, consistent with the text's decomposition.

The 6.2 played examples still need linked pictures for fraction simplification and arithmetic in the final coordinate steps of Example 6.1 and the equal-mass and fraction operations of Example 6.3. In 6.11 Example 6.12, the halving of $I$ to obtain the kinetic-energy coefficient needs a linked picture, and the conversion from centimetres to metres has no conversion picture; the latter was requested. All newly written calculations and animations need visual review. These are known violations of the handoff calculation-picture rule, not checker-cleared work.

The prescribed checker was rerun after rebuilding: **10 notes, 15 problems**. Two flags in 6.2 are coordinate strings inside the exact copied parameters of Fig. 6.9. Thirteen in 6.11 are strings inside exact copied parameters of Table 6.2 and Fig. 6.30, including internal point identifiers. Editing these would conflict with the explicit requirement to copy `params` exactly, so they were retained. The 6.11 keyword check was skipped because name resolution failed. No shared checker or figure code was edited. The checker examines existing files and is not evidence of source coverage or calculation-player compliance.

A figure request was added for the incorrect differential in the rotational work row of Table 6.2; the source figure parameters were left intact. A request was also added for the 6.12 centimetre-to-metre conversion picture. No interactive browser or phone-width review was possible in this continuation; no browser tool was available. The source files for 6.2 and 6.11 were read in full and no truncation was identified; 6.7 and 6.8 still require a full source audit. `_chapter.json` lists no skipped chunks. No git command, model API, database write, or shared-code or figure-code edit was used.

## Latest continuation: 6.7 and 6.8 drafted; chapter still incomplete

All 12 note files now exist. **The chapter is not complete:** the checker still reports 15 problems, some worked calculations lack their required linked pictures, and source coverage and interactive figures need review. Sections 6.7 and 6.8 were drafted in this session; their textbook source was read in full. The supplied 6.7 subtopic order places relation and conservation before the named torque and momentum subsections. The decision was to introduce torque and particle angular momentum in the first supplied subtopic, then treat conservation, torque properties, systems, and the straight-line example in the remaining supplied order. This does not strictly preserve the original source order and needs editorial review. The source uses “torque or couple” for moment of force in 6.7 and defines a couple as a force pair in 6.8; both source usages are retained.

| Topic | Supplied subtopics (authored / total) | Blocks | Book figures | Worked examples | Remaining work |
|---|---:|---:|---:|---|---|
| 6.1 | 2 / 2 | 20 | 6 / 6 | None in source | Interactive and source-coverage review. |
| 6.2 | 2 / 2 | 23 | 5 / 5 | 6.1 and 6.3 played; 6.2 symmetry | Two checker flags in copied figure parameters; Example 6.1 fraction and final-coordinate arithmetic and 6.3 equal-mass/fraction operations need linked calculation pictures. Interactive review. |
| 6.3 | 2 / 2 | 12 | 1 / 1 | None in source | Interactive and source-coverage review. |
| 6.4 | 1 / 1 | 12 | 2 / 2 | None in source | Interactive and source-coverage review. |
| 6.5 | 1 / 1 | 10 | 1 / 1 | 6.4 played | Scalar multiplication and intermediate addition need linked pictures; source question and printed solution disagree on a vector sign, as detailed above. Interactive review. |
| 6.6 | 4 / 4 | 18 | 3 / 3 | None in source | Interactive and source-coverage review. |
| 6.7 | 5 / 5 | 25 | 2 / 2 | 6.5 vector product and 6.6 straight-line proof, both written | Checker 0. The user permits vector products as plain lines; source order versus supplied subtopic order needs review. Interactive review. |
| 6.8 | 3 / 3 | 35 | 10 / 10 | 6.7 couple proof in text; 6.8 and 6.9 played | Checker 0. Examples 6.8 and 6.9 have only their weight products animated: add linked pictures for remaining calculations, including simultaneous-equation solution, moment equation rearrangement and numerical root. Unit conversion, inverse tangent and exact-radical arithmetic pictures requested. Review all calculated results and animations, and the location and links of every figure. |
| 6.9 | 3 / 3 | 18 | 2 / 2 | Two unnumbered symbolic cases | Convert the ring and two-mass rod cases to played solutions where required, or establish and request a missing tool. Interactive review. |
| 6.10 | 2 / 2 | 12 | 1 / 1 | 6.10 derivation; 6.11 played | Calculation-player and interactive review; rpm conversion picture requested. |
| 6.11 | 3 / 3 | 18 | 3 / 3 | 6.12 played | Thirteen checker flags in copied figure parameters; add linked picture for halving moment of inertia; unit-conversion picture requested. Interactive review. |
| 6.12 | 3 / 3 | 15 | 1 / 1 | None in source | Interactive and source-coverage review. |

Subtopics in 6.7: Relation between torque and angular momentum; Conservation of angular momentum; 6.7.1 Moment of force (Torque); 6.7.2 Angular momentum of a particle and system of particles; Angular momentum of a particle. Subtopics in 6.8: Translational and Rotational Equilibrium; 6.8.1 Principle of moments; 6.8.2 Centre of gravity. Exact keys and IDs are in the builders. Figure counts include only source entries with a book reference, including the table in 6.11. Each new builder embeds copied source figure metadata and does not require the ignored source dumps to rebuild.

The latest prescribed checker run after rebuilding reports **12 notes, 15 problems**: two strings in the exact copied Fig. 6.9 parameters and thirteen in the exact copied Table 6.2 and Fig. 6.30 parameters. Changing these in the builders would violate the explicit instruction to copy figure parameters exactly, and some are internal identifiers; no shared checker or figure code was changed. The 6.11 keyword check was skipped due to name-resolution failure. A clean checker result remains unattained. Passing structural checks does not establish completeness or correct animation.

The 6.8 source ends after the ladder reaction angle without an explicit closing marker; the numerical solution itself appears complete. No skipped or untagged chunks are listed in `_chapter.json`. The previous reports' source discrepancies and figure requests remain applicable. Added requests for the 6.8 unit conversion and the 6.9 example's inverse tangent and radical arithmetic. No browser or phone-width interactive review was performed. No git command, model API, database write, shared-code edit or figure-code edit was used.

## Latest continuation: calculation and figure-parameter review

Status: **incomplete**. All 12 topics have draft notes, but none is being certified as fully complete without the outstanding source/interactive review and calculation work listed below. No topic is missing its note file. The exact subtopic names, keys and IDs are recorded in the builders; the table in the previous continuation gives per-topic subtopic, block, figure and example counts and remains current. For checker status, only 6.2 and 6.11 have reported problems; the other ten topics have no reported structural problems.

This continuation corrected the ladder prose in 6.8: the wall is frictionless and the floor supplies friction. Example 6.8 now includes linked pictures for the load weight, moment product, difference of reactions and both reaction values. Example 6.4 in 6.5 now has linked pictures for each scalar-product multiplication and the addition and subtraction. Example 6.12 in 6.11 now includes a linked equation picture for the kinetic-energy coefficient. The build succeeds, including the solution-player checks. The new pictures have not been played in a browser.

All source figures with a book reference were programmatically checked against their corresponding note: each appears once, with exactly matching `tool` and `params`. Caption action wording was checked mechanically, not by playing the figures. Figure 6.30 uses a tracing instruction because its source caption describes a static geometry and gives no Play, tap or slider action. A browser executable was not found, and no interactive or phone-width review was done.

The prescribed checker after rebuilding again reports **12 notes, 15 problems**. In 6.2 it flags two coordinate strings in the exact copied Fig. 6.9 parameters. In 6.11 it flags five strings in the exact copied Table 6.2 parameters and eight strings in Fig. 6.30 parameters, including internal `P1` references. The explicit exact-copy rule takes precedence over modifying those values merely to satisfy the style checker; changing internal references could also break the figure. The 6.11 keyword check was skipped due to name-resolution failure. No shared checker, figure code, or source figure parameters were changed. Achieving zero checker findings requires the owner to correct the checker or the upstream figure metadata, neither of which this task authorizes editing.

Still outstanding: 6.2 Examples 6.1 and 6.3 need linked pictures for their fraction/equal-mass calculations; 6.8 Example 6.9 needs additional linked calculations, including its root and moment equation, and review of rounded values; 6.9's two symbolic moment-of-inertia cases need a calculation-player assessment; 6.10's calculation player needs review. Unit-conversion, inverse-tangent and exact-radical tool gaps remain recorded in `FIGURE_REQUESTS.md`. Earlier report notes about source order, the 6.5 sign discrepancy, 6.10 initial-position correction, 6.12 torque assumption, and possible 6.8 truncation remain applicable. `_chapter.json` lists no skipped chunks. The ten checker-clean topics are not thereby certified for complete source coverage. No git command, model API, database write, shared-code edit or figure-code edit was used.

## Latest continuation: 14 November 2026

**Status: incomplete.** Drafts exist for all 12 topics; none is certified complete because full source coverage and interactive figure review have not been completed. The immediately preceding per-topic table records the current subtopic and block counts, textbook-figure counts, and examples. Its remaining-work entries still apply except for the additions below. No topic lacks a draft; the outstanding work is verification and corrections across the chapter, especially 6.2, 6.8 and 6.9.

This continuation added linked decimal-column pictures for the total mass and coordinate sum in 6.2 Example 6.3. Its final division and fraction simplification still need a linked picture, as do the fraction simplifications in Example 6.1. In 6.8 Example 6.9, linked pictures now show the numerical square root for the height and the squared components, their sum and the numerical square root for the floor reaction. The exact-radical wall-reaction rearrangement and inverse tangent remain written; a tool request already records these gaps. The numerical floor-reaction picture uses the rounded $34.6\ \mathrm N$ component, and its result $199.03\ \mathrm N$ rounds to $199.0\ \mathrm N$. The symbolic ring and two-mass cases in 6.9 remain to be assessed against the played-calculation requirement; 6.10's player remains to be reviewed. No animation was visually reviewed.

After rebuilding, the prescribed checker reports **12 notes, 15 problems**: 2 in 6.2 and 13 in 6.11. These are style warnings in parameters copied exactly from Fig. 6.9, Table 6.2 and Fig. 6.30, including point identifiers. The decision is to preserve the required exact parameters; altering them or the shared checker is not authorized. The 6.11 keyword check was skipped because name resolution failed. An independent comparison confirms every book-referenced figure occurs exactly once with matching source `tool` and `params`, and every supplied subtopic key and ID matches in all 12 notes. This does not establish that the labels, figure placement, teaching coverage, or animations are correct. Browser and phone-width review remains outstanding.

The previous source discrepancies, possible 6.8 truncation, source-order decisions and open requests remain as documented above. `_chapter.json` lists no skipped chunks. The remaining 15 checker findings, skipped keyword check, unreviewed source coverage and unplayed figures prevent the requested zero-problem, fully verified completion. No git command, model API, database write, or shared-code or figure-code edit was used in this continuation.

## Audit fixes

The following decisions supersede the relevant earlier entries in this report. All listed audit findings were addressed in the builder modules.

- 6.1 motion-summary — Fixed: specified translation and rotation about a fixed axis for the cylinder on the incline.
- 6.5 cross-properties — Fixed: defined the null vector and included the magnitude reasoning for self-products and perpendicular unit vectors.
- 6.5 Example 6.4 — Fixed: used the negative final component of the second vector to match the printed worked calculation, and corrected both products and the reverse product. The source question itself prints a positive component; the modified question is a deliberate resolution of that inconsistency.
- 6.6 angular-acceleration-list — Fixed: added the fixed-axis directions before the scalar relation.
- 6.7 relation-intro — Fixed: described the force as perpendicular to the door's plane at its outer edge.
- 6.7 torque-figure — Fixed: replaced “moment arm” with the perpendicular distance from the origin to the force's line of action.
- 6.7 system-torque — Fixed: added the external and internal torque decomposition, their meanings, and the intermediate total-torque relation.
- 6.8 equilibrium-conditions, momentum relations — Fixed: added the force and torque rates of change of linear and angular momentum.
- 6.8 equilibrium-conditions, external scope — Fixed: specified external forces and torques unless stated otherwise.
- 6.8 partial-a / partial-b — Fixed: named partial equilibrium and stated both combinations.
- 6.8 partial-b — Fixed: specified anticlockwise rotation.
- 6.8 couple-definition — Fixed: included the source's “couple or torque” terminology.
- 6.8 lever-forces — Fixed: described the parallel forces and their usual perpendicularity to the lever.
- 6.8 lever-terms — Fixed: defined load and effort in the source's terms.
- 6.8 gravity-com — Fixed: included the uniform-gravity equation and connected it to the centre-of-mass definition; the explanation makes the orientation reasoning explicit.
- 6.9 inertia-energy-formula — Fixed: included the total kinetic-energy summation before factoring out angular speed.
- 6.9 inertia-properties — Fixed: added mass, shape, size, distribution and axis dependence.
- 6.9 gyration-definition — Fixed: included the geometric-property statement for the body and chosen axis.
- 6.10 Example 6.11 — Fixed: removed the erroneous coefficient equation and showed the correct second term.
- 6.10 rotation-position — Fixed: stated the kinematics scope and later treatment of dynamics.
- 6.11 Example 6.12 — Fixed: used angular acceleration and angular displacement throughout and removed the unrelated coefficient calculation. The linked division pictures use scaled integer divisions because the equation tool does not accept Greek variable names.
- 6.12 axis-torque — Fixed with the source treatment's necessary assumption: when perpendicular torque components vanish, the perpendicular angular-momentum component is constant. Fixed-axis rotation alone does not establish this for arbitrary constraint torques.
- 6.12 chair-diver, diver timing — Fixed: removed the unsupported timing of the tuck.
- 6.12 symmetry-cancellation — Fixed: stated the non-equality and non-axial direction for a nonsymmetric body in general; “in general” allows special configurations where the perpendicular component also vanishes.
- 6.12 applications — Fixed: described the pirouette as spinning about a tip-top on the toes of one foot.
- 6.12 chair-diver, setup — Fixed: added folded arms, feet off the ground, a friend rotating the chair rapidly, and subsequent horizontal arm extension.

After rebuilding, the prescribed checker reported **12 notes, 0 problems**. Its 6.11 keyword check was skipped because name resolution failed, so this result does not cover that check. The pre-existing outstanding calculation-picture and interactive-review limitations recorded above were not assessed or resolved by these audit fixes. No git command, model API, database write, figure-code edit, or shared-code edit was used.
