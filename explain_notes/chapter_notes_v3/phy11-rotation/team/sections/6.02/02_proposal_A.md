# Designer A proposal — 6.02 Centre of mass

## Story spine

**If a whole object is complicated, when can one point stand in for where its mass is?** Begin with the familiar balance puzzle: a ruler with a heavy clip no longer balances at its midpoint. Let the weighted position idea grow from two visible masses, then extend it coordinate by coordinate, to a whole solid made of tiny pieces. Symmetry becomes a shortcut only after students can say what is being weighted. End by contrasting an outline, point masses, and filled laminae, so “the centre” never gets mistaken for a geometric guess.

## Core route

A student following only the core route should grasp: (1) mass-weighted average in one dimension; (2) apply it separately to x and y; (3) the vector form is the same rule; (4) a continuous body replaces tiny mass sums with integrals; (5) use symmetry when the mass distribution has that symmetry. JEE extensions are clearly marked: non-uniform density integrals, removing/transferring mass, regular polygon with a missing vertex, and half/quarter-disc integrals.

## Teaching sequence

### Turn 1 — The ruler stops balancing at its midpoint
- **Purpose:** Establish the question and overturn “centre means middle.” Ask students to predict which way the balance point shifts when a heavy clip is attached.
- **Explain/build:** Use a simple annotated ruler sketch with two masses and a support point. Build intuition that a heavier mass pulls the balance point toward itself; distinguish mass distribution from outline. Do not define the formula before the prediction.
- **Source coverage:** Motivation and significance of the centre of mass; Figure 6.7 setup (two particles, common x-axis, origin O, positions x₁,x₂, masses m₁,m₂, point C at X).

### Turn 2 — Make the balance prediction calculable
- **Purpose:** Derive the two-mass weighted mean, then generalize without losing the meaning of each term.
- **Explain/build:** Start with x₁=0, x₂=10 m; compare equal masses with unequal masses. Derive (X=(m_1x_1+m_2x_2)/(m_1+m_2)) as a mass-weighted mean; show equal masses reduce to the midpoint. Extend to n collinear particles, explain sigma and (M=sum m_i), and retain signed coordinates. Use Creative Option 1, Line tab, as specified. Include a small table showing each mass, coordinate, product (m_ix_i), and total.
- **Source coverage:** Eqs. (6.1), (6.2); equal-mass two-particle special case; definition of (M), sigma notation, shared origin; Fig. 6.7.

### Turn 3 — A triangle asks for two answers
- **Purpose:** Move from a line to a plane and separate x and y bookkeeping.
- **Explain/build:** Introduce three point masses at triangle vertices. Calculate x and y weighted averages independently, first with general symbols, then solve NCERT Example 6.1 step by step using its exact coordinates and masses. Explain that equal masses give coordinate averages and the triangle's centroid, while 100 g, 150 g, 200 g do not. Use Creative Option 1, Triangle tab; contrast point particles with a filled triangle silhouette only as a labelled comparison.
- **Source coverage:** Eqs. (6.3a,b), equal-mass coordinate averages, centroid statement for three equal point masses; Example 6.1 and Figure 6.9, including O=(0,0), A=(0.5,0), B=(0.25,0.25√3) m and the NCERT results.

### Turn 4 — The same rule in space, and a useful origin
- **Purpose:** Show that 3D/vector notation compresses the coordinate calculations without changing the physics.
- **Explain/build:** Add z; write all coordinates and the position vectors explicitly, then combine into \(\mathbf R=\sum m_i\mathbf r_i/M\). Emphasize that the numerator is a vector sum. Choose the CM as origin and interpret \(\sum m_i\mathbf r_i=0\) as cancellation of weighted vectors, not particles coinciding or disappearing. Include an annotated 3D axes sketch.
- **Source coverage:** Eqs. (6.4a–d), definitions of \(\mathbf r_i\), \(\mathbf R\), M and index i; vector-sum note; CM-origin condition.

### Turn 5 — From countless particles to an integral
- **Purpose:** Make integration feel like finer bookkeeping rather than a new centre-of-mass rule.
- **Explain/build:** Treat a rigid body as closely packed particles; replace impractical atom-by-atom sums with elements \(\Delta m_i\). Show approximate coordinate averages, then refine elements so sums tend to \(\int dm=M\) and first moments to \(\int x,dm\), etc. Arrive at Eqs. (6.5a,b) and the continuous CM-origin conditions (6.6). Use Creative Option 2, sum-to-integral strip reveal, with a uniform rod as the main example. State what a homogeneous body means. Solve Exemplar 7.7 here as the labelled JEE extension: use its given non-uniform linear density, keep numerator and denominator integrals distinct, and check b=0.
- **Source coverage:** Rigid body as closely packed particles; continuous mass distribution; \(\Delta m_i\) approximation and limiting process; all sum-to-integral replacements; Eqs. (6.5a,b), (6.6); homogeneous definition; Figure 6.8 setup.

### Turn 6 — Symmetry finds centres without summing everything
- **Purpose:** Teach the cancellation reason and its limits.
- **Explain/build:** For a uniform thin rod centred at the origin, pair each element at x with equal dm at −x; show first moments cancel and CM is geometric centre. Extend the same origin-reflection argument to homogeneous ring, disc, sphere, and the stated thick rods of circular or rectangular cross section. Use Creative Option 3, Rod and Other symmetric shapes. Solve Exemplar 7.1 (bangle: CM in the empty centre) and 7.2 (shell plus sand shifts below centre, but stays on symmetry axis). Flag that symmetry of the outline alone is insufficient when the mass distribution is uneven.
- **Source coverage:** Figure 6.8; rod reflection symmetry and cancellation; symmetry extension to homogeneous rings, discs, spheres, thick rods; geometric-centre conclusion.

### Turn 7 — Filled shapes, missing pieces, and a final map
- **Purpose:** Distinguish different mass distributions with similar geometry, apply centroid and composite-body reasoning, then retrieve the route.
- **Explain/build:** Solve NCERT Example 6.2 using thin strips parallel to a base, strip midpoints and the median; repeat for the other medians to locate the centroid. Compare this uniform triangular lamina with Example 6.1's unequal vertex particles. Solve Example 6.3 with its three 1 m squares, equal 1 kg masses, centres, and weighted averages; explain the diagonal symmetry that places the result on OD and generalize to unequal square masses. Use Creative Option 3, Triangle and Compare vertex particles. Then solve Exemplar 7.6 (transfer a quadrant-I piece to origin: new CM in III), 7.22 (vacant polygon vertex), and 7.23 (half and quarter discs) as clearly labelled JEE extensions. Close with a decision flowchart: point masses → weighted sums; continuous body → integral; stated symmetry → cancellation; composite/removal → add pieces or subtract/relocate signed first moments.
- **Source coverage:** Example 6.2 and Figure 6.10 (parallel strips, midpoints, median LP, medians MQ and NR, concurrence G); Example 6.3 and Figure 6.11 (three squares, coordinates, 3 kg total, 5/6 m results, line OD, unequal-mass question); contrast of distributions.

## Coverage table

| Source idea, equation, example or figure | Turn |
|---|---:|
| Two particles on x-axis, O, (x_1,x_2,m_1,m_2,C,X); Fig. 6.7 | 1–2 |
| Two-particle CM, Eq. (6.1), mass-weighted mean | 2 |
| Equal two masses give midpoint | 2 |
| n collinear masses, Eq. (6.2), sigma, common origin, (M=sum m_i) | 2 |
| Three non-collinear particles and coordinates ((x_i,y_i)) | 3 |
| Planar CM equations (6.3a,b) | 3 |
| Three equal masses: coordinate averages and centroid | 3 |
| Example 6.1, 100/150/200 g, side 0.5 m, coordinates and results; Fig. 6.9 | 3 |
| n particles in space; Eqs. (6.4a–c), index and total mass | 4 |
| Definitions of (\(\mathbf r_i\), \(\mathbf R\)); vector sum Eq. (6.4d) | 4 |
| Origin at CM: \(\sum m_i\mathbf r_i=0\) | 4 |
| Rigid body as closely packed particles; continuous distribution and \(\Delta m_i\) | 5 |
| Approximate coordinates from mass elements; refinement limit and all sum-to-integral transitions | 5 |
| Continuous coordinate and vector equations (6.5a,b) | 5 |
| CM-origin conditions, integral vector and coordinate forms (6.6) | 5 |
| Homogeneous body definition; regular shapes and geometric centres by symmetry | 5–6 |
| Fig. 6.8; thin rod, paired equal elements at ±x, cancellation | 5–6 |
| Symmetry extension to rings, discs, spheres, thick rods of circular/rectangular section | 6 |
| Example 6.2, triangular lamina, strips, midpoints, three medians and centroid; Fig. 6.10 | 7 |
| Example 6.3, L-shape of three squares, masses/centres, X=Y=5/6 m, OD symmetry, unequal mass question; Fig. 6.11 | 7 |

## Worked examples

| Level | Example | New move / target mistake |
|---|---|---|
| Easy | Two masses at x=0 and x=10 m; compare equal masses and 1:3 masses | Introduces weighted average; targets ordinary averaging and assuming the CM is always the midpoint. |
| NEET | NCERT Example 6.1, solved fully with Given / To find / Picture / Idea / numbered Steps / Answer / Check / Common mistake | Applies separate coordinate sums; targets swapping x/y coordinates, omitting the origin particle's zero term, and confusing particles with a filled lamina. |
| JEE extension | Exemplar 7.7, non-uniform rod density | Uses (dm=\rho(x)dx); targets putting the same integral in numerator and denominator or dropping the density factor. |
| JEE extension | Exemplar 7.23, half-disc and quarter-disc | Uses symmetry plus area integrals; targets confusing radius with centroid distance and overlooking a zero coordinate by symmetry. |
| JEE extension | Exemplar 7.22, regular polygon with one vacant vertex | Uses vector sum of a symmetric complete set then removes one contribution; targets dividing by nm rather than actual ((n-1)m). |

Every worked example and Exemplar solution should follow the team’s full step-by-step format: Given, To find, Picture where useful, Idea and why, numbered one-move steps with units, Answer, Check, and Common mistake. For MCQs, identify why distractors fail.

## Exemplar problems

| Problem | Placement | What it tests / target trap |
|---|---|---|
| 7.1 | Turn 6 | Uniform bangle’s CM is in its empty centre; CM need not be material. |
| 7.2 | Turn 6 | Composite shell and sand; horizontal symmetry locates axis, extra lower mass shifts CM down; don’t put it at geometric centre. Redraw the Exemplar figure with the indicated R/2 points and A–D. |
| 7.6 | Turn 7 | Relocating a quadrant-I mass to origin changes first moment opposite to its old position; resulting CM is in III. |
| 7.7 | Turn 5, JEE extension | Non-uniform continuous density; ratio of first moment to total mass. |
| 7.22 | Turn 7, JEE extension | Vector sum for regular n-gon less vacant vertex; denominator is remaining mass. |
| 7.23 | Turn 7, JEE extension | Polar-coordinate integrals for uniform half-disc and quarter-disc, with symmetry and distance checks. |

## Tables and flowcharts

1. **Contribution ledger (Turns 2–3):** columns for (m_i), coordinates, (m_ix_i), (m_iy_i), and total mass; helps prevent coordinate mixing and missed signs.
2. **Which CM tool? (Turn 7 flowchart):** finite point masses → sum; distributed body → integral; matching opposite elements → symmetry cancellation; composite or removed/transferred part → combine or update first moments. Show assumptions at each branch.
3. **Same outline, different distribution (Turn 7 comparison):** three unequal vertex particles vs equal vertex particles vs uniform triangular lamina; distinguishes mass-weighting from geometry and explains why Example 6.1 is not Example 6.2.
4. **Scalar and vector forms (Turn 4–5 table):** 1D, 2D, 3D and continuous versions side by side, with the common denominator/total mass made explicit.

## Risks and safeguards

- **A weak student may treat CM as the ordinary coordinate average.** Keep mass markers visibly different in size, expose each (m_ix_i) contribution, and compare equal versus unequal masses before stating the general rule.
- **Coordinate signs and origins can silently change answers.** Mark axes, units and origin in every figure; use signed contributions and state all coordinates refer to one common origin.
- **The vector formula may seem like a new law.** Expand it into x, y, z components before recombining; explicitly call the numerator a vector sum.
- **The CM-origin identity may be read as every particle being at the origin.** Draw particles at different positions and show their weighted vectors cancel.
- **The integral can feel disconnected from particles.** Animate refinement of the same mass elements and show numerator and denominator sums converging separately.
- **Students may infer CM must lie inside material, or use symmetry of outline alone.** Use the bangle and sand-filled shell Exemplar figures; repeatedly say symmetry must belong to the mass distribution.
- **The equal-mass triangle centroid and uniform triangular lamina are different setups.** Label the three point masses separately from the filled sheet and compare their mass distributions directly.
- **Example 6.3 could make equal-mass averaging appear universally valid.** State that 1 kg per square follows from a uniform plate partitioned into equal-area squares; for unequal square masses use the weighted formula. Explain (X=Y) by the diagonal symmetry, not coincidence.
- **JEE extensions could overwhelm the core route.** Place 7.7, 7.22 and 7.23 in visually marked extension boxes after the underlying rules, while retaining short core retrieval checks before each extension.
