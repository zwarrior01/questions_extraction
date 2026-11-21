# Designer B proposal — 6.02 Centre of mass

## Story spine

**Exam question:** Given a collection or shape, where is its centre of mass, and how do I choose between symmetry, a weighted sum, and an integral? Build the answer as a decision route: identify whether mass is discrete or continuous; choose coordinates and an origin; use symmetry when it is genuinely available; otherwise calculate first moments divided by total mass. Keep asking whether a geometric centre is justified by the *mass distribution*, not merely by the outline.

## Teaching sequence

### Turn 1 — Predict before calculating: what does “centre” mean?
**Purpose:** Establish the testable idea that CM is a mass-weighted position and can be in empty space.

**Build:** Start with a light and heavy point mass on a line; ask a prediction for how CM shifts as one mass grows. Use the Creative's linked Line/Triangle SVG lab, Line tab. Show signed positions, mass markers, mᵢxᵢ, total mass and live X. Explain the two-particle rule as a weighted mean; equal masses reduce to the midpoint. Extend to n particles and define Σ and M=Σmᵢ. Preview a uniform bangle whose CM is its empty centre.

**Source coverage:** Eq. 6.1, equal-mass midpoint, Eq. 6.2, sigma and total mass; Fig. 6.7.

### Turn 2 — Coordinate components and the triangle trap
**Purpose:** Prevent averaging vertices without masses when masses differ.

**Build:** Switch the lab to Triangle using source coordinates O, A, B and masses 100, 150, 200 g. Calculate X and Y separately, preserving units and common denominator. Obtain C=(5/18, √3/9) m; compare it with the geometric centroid. Then set all three masses equal and show coordinate averages place CM at the centroid. Label this as three point particles, not a filled sheet.

**Source coverage:** Eqs. 6.3a–b, equal-mass coordinate averages/centroid; Example 6.1 and Fig. 6.9.

### Turn 3 — From particles to a rigid body: sums become integrals
**Purpose:** Make continuous-body calculation a refinement of the same weighted average.

**Build:** Use the Creative's Sum-to-integral strip reveal. Begin with Δm pieces and coordinate-weighted sums, refine, then reveal ∫dm=M and ∫x dm, ∫y dm, ∫z dm. Derive X,Y,Z=(1/M)∫(x,y,z) dm componentwise and R=(1/M)∫r dm. Describe a rigid body as closely packed particles approximated by a continuous mass distribution. Distinguish dm from length/area elements; when using density, define its relation explicitly.

**Source coverage:** n-particle 3D system, Eqs. 6.4a–d, definitions of rᵢ and R; rigid body and mass elements; sum-to-integral limits; Eqs. 6.5a–b; Fig. 6.8 setup. Use bold/KaTeX vector notation only.

### Turn 4 — Choose the origin; use symmetry only when earned
**Purpose:** Make symmetry a fast method with a clear condition and expose the CM-origin identity.

**Build:** Put a uniform thin rod around its geometric centre. Animate paired equal dm at +x and −x; show cancellation of first moments and derive CM at the centre. Generalize source reflection symmetry to homogeneous rings, discs, spheres, and thick rods with circular or rectangular cross-section: each element at (x,y,z) has an equal counterpart at (−x,−y,−z). State that choosing CM as origin gives R=0, ∫r dm=0 and each coordinate first-moment integral zero (Eq. 6.6). Contrast with nonuniform distributions where outline alone does not locate CM.

**Source coverage:** Eqs. 6.5–6.6, reflection-pair argument, homogeneous-body definition and symmetry conclusions; Fig. 6.8.

### Turn 5 — Shape reasoning: triangle lamina and composite L
**Purpose:** Separate a continuous lamina from vertex point masses, then teach composite-body bookkeeping.

**Build:** Use the Creative's shape comparison. For a uniform triangular lamina, animate narrow strips parallel to one base; each strip's CM is its midpoint, so the whole CM lies on that median. Repeat for the other two directions; intersection is centroid G. Then divide the uniform L lamina into three 1 m squares, each 1 kg. Draw each centre and calculate coordinates as weighted averages, giving (5/6,5/6) m. Explain why it lies on OD (the mass distribution has diagonal reflection symmetry); invite a changed-mass version using the same weighted-coordinate method.

**Source coverage:** Example 6.2 and Fig. 6.10; Example 6.3, Fig. 6.11, square centres, X=Y=5/6 m, OD symmetry and different-mass question.

### Turn 6 — Exam route: pick the method, then solve the assigned set
**Purpose:** Consolidate method selection across MCQ, vector and integral applications.

**Build:** Present a decision flowchart: discrete points → coordinate/vector weighted sum; continuous known density → ∫r dm/∫dm; symmetric homogeneous body → symmetry; composite shape → split into pieces and weight their centres; CM-origin problem → total first moment is zero. Work assigned Exemplar 7.1, 7.2, 7.6, 7.7, 7.22 and 7.23 in grouped, fully step-by-step solutions (Given, To find, Picture, Idea, numbered steps with units, Answer, Check, Common mistake; MCQs explain distractors). Redraw supplied Exemplar figures as SVG, especially 7.2 and 7.6/Fig. 7.3. For 7.6 state the linked 7.5 setup: piece Q is removed from quadrant I of a uniform square and glued at its centre; original CM was at origin. For 7.7 use ρ(x)=a(1+bx²) on 0≤x≤1. For 7.23 derive half-disc and quarter-disc values with polar area element, symmetry and explicit limits.

**Source coverage:** Retrieval/reapplication of all ideas above. Exemplar content supplements rather than replaces the source examples.

## Coverage table

| Source idea, equation, example or figure | Turn |
|---|---:|
| Fig. 6.7: two particles at x₁,x₂ from O; CM C | 1 |
| Eq. 6.1; mass-weighted mean; equal masses imply midpoint | 1 |
| Eq. 6.2; n collinear masses; sigma notation and M=Σmᵢ | 1 |
| Three non-collinear particles; coordinate-wise Eqs. 6.3a–b | 2 |
| Equal three masses: coordinate averages and triangle centroid | 2 |
| Example 6.1: masses, side, coordinates, X=5/18 m, Y=√3/9 m; why not geometric centroid; Fig. 6.9 | 2 |
| General n-particle 3D system; Eqs. 6.4a–c; M=Σmᵢ | 3 |
| Position-vector definitions and Eq. 6.4d; vector sum; CM-origin Σmᵢrᵢ=0 | 3–4 |
| Rigid body as closely packed particles; continuous approximation by Δmᵢ | 3 |
| Refinement: ΣΔm→∫dm=M and coordinate sums to integrals | 3 |
| Eqs. 6.5a–b, continuous-body coordinates and vector expression | 3 |
| CM as origin: R=0, ∫r dm=0, Eq. 6.6 coordinate identities | 4 |
| Homogeneous definition; rings, discs, spheres, rods; reflection symmetry | 4 |
| Fig. 6.8 paired rod elements; rod CM at geometric centre | 3–4 |
| Example 6.2: triangular lamina strips, medians and centroid; Fig. 6.10 | 5 |
| Example 6.3: 3 squares, 1 kg each, centres, X=Y=5/6 m, OD symmetry, altered masses; Fig. 6.11 | 5 |

## Worked examples: easy → NEET → JEE

1. **Easy:** Two point masses at x=−2 m and x=6 m, with masses 1 kg and 3 kg. Calculate X; check it lies nearer the heavier mass and between the positions. **Trap:** averaging positions to get the midpoint.
2. **NEET (source Example 6.1):** Three unequal masses at equilateral-triangle vertices. Calculate X,Y separately with coordinates and units. **Trap:** assuming CM is the geometric centroid because positions form an equilateral triangle.
3. **JEE (Exemplar 7.7):** Use ρ(x)=a(1+bx²) on [0,1] m, evaluate numerator and denominator integrals separately, cancel a, and choose the correct option. **Trap:** using ∫xρdx alone or putting the wrong integral in the denominator. Add 7.23 as a harder shape-integral application; clarify it extends beyond the source's symmetry-only results.

## Exemplar problems

| Problem | Placement and test |
|---|---|
| 7.1 | Turn 6, symmetry and CM outside material: uniform bangle CM is at the empty centre; select (d), reject solid objects. |
| 7.2 | Turn 6, composite distribution: symmetry fixes vertical axis, added sand shifts CM below centre; identify C using bounds and redraw Fig. 7.1. |
| 7.6 | Turn 6, relocation of mass: reference 7.5 setup; removing quadrant-I mass and placing it at origin shifts CM to quadrant III. Explain first-moment change and redraw Fig. 7.3. |
| 7.7 | Turn 6, nonuniform continuous rod: integrate xρ(x) over ρ(x), answer (a), test uniform limit b=0. |
| 7.22 | Turn 6, vector symmetry: occupied vertex sum is −a; divide by (n−1)m, yielding R=−a/(n−1). Check n=2. |
| 7.23 | Turn 6, continuous lamina integration: half-disc 4R/(3π) along symmetry axis; quarter-disc coordinates each 4R/(3π). Check both below R. |

## Tables and flowcharts

- **Method-choice flowchart:** Discrete vs continuous; symmetry vs calculation; composite pieces; coordinate vs vector form; CM-origin simplification.
- **Confusion table:** Point masses at triangle vertices vs uniform triangular lamina; unequal vs equal masses; geometric centre vs CM; CM inside material vs possibly in empty space.
- **Small equation map:** 1D → 2D/3D coordinate-wise → vector form → continuous integral. Keep narrow or horizontally scrollable on phones.

## Risks and prevention

- **Dropping position signs:** draw an axis and retain signed xᵢ; negative coordinate means negative first-moment contribution, never negative mass.
- **Using geometric centroid for unequal point masses:** show the 100/150/200 g marker beside centroid; equal-mass toggle moves it to centroid.
- **Confusing point masses and filled lamina:** use distinct visuals and label both distributions.
- **Assuming CM must be material or supported:** use bangle example to show CM in empty space.
- **Using symmetry without checking uniformity:** define homogeneous as uniformly distributed mass; pair cancellation requires equal mirrored elements.
- **Misreading Σmᵢrᵢ=0:** label it as a mass-weighted vector sum about an origin chosen at CM, not a claim that every particle is at origin.
- **Treating integral as unrelated formula:** animate refinement of Δm sums, with numerator and total-mass denominator converging separately.
- **Mixing dm with dx or omitting density:** in 7.7 and 7.23 define dm=ρ dx for linear density or dm=σ dA for area density; retain units.
- **Sign/axis error on 7.2 and 7.6:** redraw diagrams, mark symmetry axis and quadrant, reason direction before calculation.
- **Phone crowding:** follow Creative phone notes: 390 px viewBox, labels at least 12 px, ample separation, controls below illustration, and KaTeX vector notation.

