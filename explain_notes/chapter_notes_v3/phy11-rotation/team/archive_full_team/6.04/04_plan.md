# Lead plan — 6.04 Linear momentum of a system

## Decision and rationale

Merge A's source-led decay puzzle and causal sequence (particle → vector total → CM identity → external-force law → frames) with B's concrete signed examples and system/frame/force decision method. Keep decay and binary-star teaching in separate turns, then compare them explicitly. Use the Creative's linked two-frame animated SVG lab as the main investigation and a small interactive momentum ledger as support.

Both critiques correctly identify the missing NCERT Exercise 6.3; it is required here, independently of the Exemplar allocation. Its statement is verified in `source/6.00-intro.md`: a child initially stationary relative to a uniformly moving trolley runs about on a smooth horizontal floor; find the speed of the combined CM. The answer remains V in the floor frame because the horizontal external resultant vanishes. Weight and normal forces still act. There is no figure supplied for this exercise.

No Exemplar problems are assigned to this section (`exemplar/map.md`, section allocation). Prompt 1 still supplies the required Exemplar PDF and figure-inspection instruction; do not invent an assignment or import another section's questions. Keep allocation and production instructions outside the lesson prose.

Reject the Creative decay prescription that makes the radon momentum magnitude q/(1−q) times the alpha momentum: CM-frame product momenta must have equal magnitudes for every mass ratio. Replace q with a common recoil-momentum magnitude p*. Use explicitly schematic classical masses; do not imply real nuclear mass/energy modelling. Resolve B's ambiguous recoil example by specifying that the 3 kg fragment moves right at 2 m/s.

## Eight-turn teaching route and source coverage

| Turn | Teaching move | Required coverage |
|---|---|---|
| 1 | A moving radium nucleus splits: what keeps moving simply? | Eq. 6.12, p=mv; Eq. 6.13, F=dp/dt; system boundary, common inertial frame; interacting particles may also experience external forces; initial SVG decay puzzle. |
| 2 | Build the vector ledger, compress it to the CM | Eq. 6.14, expanded n-particle vector sum; M=sum m_i; CM velocity from 6.3; Eq. 6.15, P=MV; adjustable signed-momentum ledger and easy worked calculation. |
| 3 | Find the cause of change and decide whether conservation applies | Constant total mass; step-by-step Eq. 6.16 then Eq. 6.17 using M A=F_ext; internal-pair cancellation; Eq. 6.18a; uniform straight CM motion, including rest; Eq. 6.18b and meanings of all components/constants; force decision flowchart and particle/system comparison. |
| 4 | Watch one decay in two frames | Fig. 6.13(a,b), Ra → Rn + alpha (helium nucleus), negligible external forces, unchanged total before/after, CM follows parent path, back-to-back products in CM frame; linked lab, inverse mass/speed relation and recoil worked example. |
| 5 | Watch two stars orbit while their CM drifts | Fig. 6.14(a,b), equal-mass circular binary model, opposite positions, internal gravitational forces, complex lab paths; extend same lab with binary tab; motion of CM plus motion about CM; frame comparison table and prediction/reveal. |
| 6 | Apply the law to a child and trolley | Verified NCERT Exercise 6.3, full solution, system boundary and force SVG; conserve horizontal momentum, distinguish individual trolley/child speeds from CM speed V. |
| 7 | Transfer the method to components and external impulse | Accessible 2D momentum example, explicitly extra JEE impulse example with units and interval assumptions; concrete retrieval questions with reasoned answers; synthesis and bridge to 6.5 vector product. |
| 8 | Assemble and validate the section page | Only section 6.4 teaching from the opening marker onward; exact destination, queue row T04, branch-only commit; working labs and phone checks. |

No source worked example is numbered in 6.04; its two physical illustrations must both be taught. Explain every symbol, physical assumption, vector sign, unit and equation step; preserve source equation numbering with space for tags. Restate the relevant chapter-summary CM/momentum principle and Points to Ponder about internal forces, Newton's second/third laws and splitting motion. Leave the later kinetic-energy decomposition to its assigned chapter synthesis.

## Lab specification and physics safeguards

**Supporting ledger (turn 2):** m1,m2 from 1–5 kg, signed velocities from −5 to +5 m/s; show signed particle momenta, tip-to-tail total, M and V_CM from the same state. Default (2 kg, +3 m/s), (1 kg, −2 m/s) gives P_x=+4 kg m/s and V_CM,x=4/3 m/s. One card per particle and a separate total card on phones. Independent velocity edits compare states and do not model an isolated time evolution. Arbitrary edits must never be labelled conservation.

**Main linked frame lab (turns 4–5):** one tab per physical scenario; simultaneous Lab/CM panels, side by side on desktop and stacked on phones, with a single-panel selector if useful. One shared floating-point clock, play/pause/reset and scrubber; t from −1 to 4 schematic seconds, CM drift V from 0–3 schematic speed units. Named frames beside all velocities. Explain Galilean relations r_lab=R0+Vt+r', v_lab=V+v'. Distinguish momentum from velocity arrows and state separate scales.

- Decay: breakup at t=0, fixed schematic masses m_Rn=9 and m_alpha=1 mass units, M=10; common recoil magnitude p* from 0.5–2 momentum units, direction theta from 30–150 degrees. After breakup p'_alpha=p* n and p'_Rn=−p* n; v'_i=p'_i/m_i, r'_i=v'_i t. Before breakup the parent is at CM. Add identical Vt drift in the lab. P_CM=0; P_lab=M V before and after. No q-dependent unequal CM momenta, real nuclear-data claims, or relativistic mass discussion. Changing a physical parameter resets the run to prevent unexplained jumps; switching frame keeps the physical time. Keep the heavy fragment visibly slower in CM coordinates. Recoil is an internal event, not a sustained external force.
- Binary: m1=m2=m, fixed schematic R and omega, rho=R(cos(omega t),sin(omega t)); r'_1=rho and r'_2=−rho; velocities are exact derivatives. Lab positions add R0+Vt and velocities add V. Paths, stars, midpoint CM and arrows use the same state and scales. This is the source's ideal equal-mass circular binary example, not a claim that all binaries have circular orbits. Drift slider does not change relative orbit. Different star colours plus solid/dashed trails preserve identities.
- Keep all path histories derived from analytic state, pan/fit the scene without independently scaling its linked motion, and keep captions in reserved bands outside the full motion envelope. Derive momentum ledgers numerically from displayed states and check weighted CM and momentum identities at endpoints and several intermediate times.

## Practice, comparison and decisions

Every worked solution, including conceptual Exercise 6.3 and optional extension, uses: Given (symbols, units, implied data); To find; Picture; Idea (why this law and why the tempting alternative fails); numbered Steps (equation → unit-bearing substitution → simplification); boxed Answer with units; Check; Common mistake. MCQs, if used, discuss every option. All pictures are actual SVGs; never ASCII diagrams. Labs appear in runnable HTML/SVG code blocks in the teaching chat.

- Easy ledger: 2 kg at +3 m/s and 1 kg at −2 m/s → +4 kg m/s; M=3 kg; V_CM=+4/3 m/s.
- Recoil: stationary schematic 4 kg system splits into 3 kg at +2 m/s and 1 kg at unknown velocity → −6 m/s. Equal opposite momenta, unequal speeds. Not real radium data.
- Exercise 6.3: combined CM speed stays V relative to the floor, even while child and trolley speeds change.
- Core 2D: 2 kg at (3,0) m/s and 1 kg at (−2,4) m/s → P=(4,4) kg m/s and V_CM=(4/3,4/3) m/s. No automatic conservation claim without force information.
- Extra JEE: M=4 kg, P_initial=(2,1) kg m/s, constant F_ext=(6,−8) N for 0.5 s → impulse=(3,−4) kg m/s, P_final=(5,−3) kg m/s and V_final=(1.25,−0.75) m/s. Derive impulse from Eq. 6.17; do not label it a source equation. Nonzero instantaneous force means nonzero instantaneous derivative, but a varying force can have zero net impulse across an interval.

Flowchart: choose fixed system/common inertial frame → list external forces → evaluate resultant throughout interval → zero throughout: conserve total vector and constant CM velocity → otherwise: use instantaneous system law, optionally integrate impulse; check individual components separately. Distinct branches and terminal boxes must not cross. Include zero-force-in-one-direction qualification. Nonzero force does not guarantee nonzero net impulse over a whole interval.

Tables: particle vs system momentum and force; internal interaction vs external resultant; Lab vs CM frames for both scenarios, including total momentum, CM velocity and individual motion. Stack into labelled cards or give visible swipe cues for hidden columns. Retrieval: do equal CM-frame momenta imply equal speeds? Can a zero-resultant system have moving CM? Which frame makes the binary circles obvious? What happens to CM speed when the child reverses direction? Supply reasoned answers after predictions.

## Delivery gates

Writer alone authors the final HTML. Save to `explain_notes/chapter_notes_v3/phy11-rotation/6.04-linear-momentum-of-system.html`. Update only row id `T04` to `done` in `explain_notes/chapter_notes_v3/queue.csv`; preserve the schema and other rows. Commit page and queue to `chatgpt/explain-notes` only, never main or a PR. The last prompt scopes the save to section 6.4 from the marked starting message in this shared chat.

One self-contained HTML page with inline CSS, JS and SVG and KaTeX maths; no companion lab files. No Unicode combining arrows: KaTeX \vec{} or bold vectors. Check at both 360 and 390 px, actual rendered SVG labels at least 12 px, controls at least 44 px, no clipping, equations/tag collisions or undiscoverable wide tables. Check each SVG's axis letters x,y,O against Before/After captions and other labels, including all tab states and swept paths. Continuous animation state stays separate from rounded controls; verify progression over multiple frames at 60/120 Hz, pause/resume/reset/scrub, frame and tab changes. All diagrams must respect physical scales or explicitly qualitative encodings. Keep operational routing out of student prose. The Lead creates only this plan and prompts.json at this stage.
