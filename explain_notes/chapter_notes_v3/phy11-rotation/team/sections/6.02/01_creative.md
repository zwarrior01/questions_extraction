# Creative direction — 6.02 Centre of mass

## The hardest ideas

1. **A centre of mass is a mass-weighted position, not necessarily the geometric middle.** Students may average coordinates without their masses, confuse a set of point masses with a filled shape, or assume the centre must lie inside the material.
2. **The same weighted idea works coordinate by coordinate and in vector form.** It is easy to mix coordinates, forget that the denominator is total mass, or read the CM-origin condition as saying the particles themselves are at the origin.
3. **A continuous body uses the same rule as particles, with tiny mass elements and an integral.** The sum-to-integral step can feel like a new formula rather than a limit of the discrete weighted average.
4. **Symmetry can locate a CM without calculation, but only when the mass distribution has the stated symmetry.** In particular, the centre of a uniform triangular lamina is its centroid, whereas three unequal point masses at the vertices generally are not there.

## Options

### 1. Linked “build the weighted average” lab — top pick

One responsive SVG panel with tabs **Line** and **Triangle**. On Line, show an x-axis from −5 m to 10 m, two draggable mass markers (initial positions 0 m and 10 m), radius proportional to mass, the origin, the CM marker, and signed contribution arrows `mᵢxᵢ` along the axis. On Triangle, show an equilateral triangle of side 0.5 m with draggable mass sliders at O, A and B and the computed CM; draw x and y contribution components in distinct colours. Keep the visual model discrete in both tabs.

**Controls and ranges:** Each mass slider 1–10 kg in 1 kg increments (triangle tab may offer preset 100/150/200 g and equal-mass buttons); line positions draggable within the axis, with a textual position output; reset button. Tabs are large touch buttons. The 2D tab can use the NCERT coordinates O=(0,0), A=(0.5,0), B=(0.25,0.25√3) m as a fixed geometry.

**Live changes:** Marker size, numeric mass and coordinates, total mass M, individual products mᵢxᵢ (and mᵢyᵢ in the triangle view), coordinate sums, and final CM location/value. Keep arithmetic visible as a compact substitution line, e.g. `X = Σmᵢxᵢ / Σmᵢ`. In the triangle preset, calculate `X=5/18 m`, `Y=√3/9 m`; equal masses move the marker to the centroid.

**Labels:** `O (origin)`, x and y axes with units, each `mᵢ`, `xᵢ`/`yᵢ`, `M = Σmᵢ`, `Σmᵢxᵢ`, `Σmᵢyᵢ`, and `CM (X,Y)`. State that the plotted points are particles; the triangle is not a filled lamina.

**Notice:** Increasing one mass pulls the CM toward its particle. A negative coordinate gives a negative signed contribution, not a negative mass. In two dimensions, x and y weighted sums are computed separately. Equal masses at triangle vertices give coordinate averages, hence the centroid; unequal ones generally do not.

**Ask while playing:** “If I double only the mass at A, which way should the CM move before you check the marker?”

### 2. Sum-to-integral strip reveal

A step-through visual for a uniform thin rod, with its centre as the origin. Begin with a handful of paired equal-mass blocks at `+x` and `−x`, then increase the number of smaller elements. A reveal sequence replaces `ΣΔmᵢ` by `∫dm=M` and `ΣxᵢΔmᵢ` by `∫x dm`, ending with `X=(1/M)∫x dm`. The rod can be toggled to a non-uniform illustrative distribution only if the mass elements are visibly unequal; keep the source’s uniform symmetric rod as the main case.

**Controls and ranges:** A large-step “Add finer pieces” button with 2, 4, 8, 16, 32 paired elements, plus play/pause and reset. A paired-element toggle hides/shows the matching element at the opposite coordinate.

**Live changes:** Show each pair’s equal and opposite first-moment contributions, their zero net, and the running totals `ΣxᵢΔmᵢ` and `ΣΔmᵢ`. With refinement, the visual strips narrow while the limiting integral notation appears one transition at a time. Keep the exact conclusion visible: `X=0` for this rod about its geometric centre.

**Labels:** `Δmᵢ`, `xᵢ`, `−xᵢ`, `dm`, `M`, `ΣxᵢΔmᵢ → ∫x dm`, `ΣΔmᵢ → ∫dm=M`, and `CM`. Add a short caption: the integral is the limit of the mass-element sums.

**Notice:** The continuous-body rule is the particle rule applied to finer and finer mass elements; every symmetric pair cancels its first moment. This pattern generalises to the vector expression `R=(1/M)∫r dm` and, with the origin at the CM, `∫r dm=0` (so each coordinate first moment is zero).

**Ask while playing:** “If each right-hand element has an equal mass at the mirrored left position, what happens to the pair’s contribution to `∫x dm`?”

### 3. Symmetry and shape comparison

A tap-through comparison card with three visual states: (a) a thin uniform rod marked with mirrored equal-mass pairs; (b) uniform ring, disc, sphere and thick rod icons sharing a geometric-centre CM marker; (c) a triangular lamina filled with narrow strips parallel to a base, with strip midpoints tracing a median. Tapping “show the other directions” overlays the other two medians and their concurrence at centroid G. A final toggle compares that filled uniform lamina with the three unequal vertex particles from Example 6.1, whose CM is distinct.

**Controls and ranges:** Touch-friendly tabs `Rod`, `Other symmetric shapes`, `Triangle`; on Triangle, `Show strips`, `Show all medians`, and `Compare vertex particles` toggles. No continuous fine slider is needed.

**Live changes:** Strip midpoints highlight one by one along a median; all three medians meet at G. In comparison mode show the lamina’s centroid and the unequal-particle CM as separately labelled markers (optionally include the source values `(5/18, √3/9) m`).

**Labels:** `uniform`, `equal mass dm`, `−x / +x`, `geometric centre`, `median`, `midpoint`, `centroid G = CM`, and `point masses: 100 g, 150 g, 200 g`. Make the contrast explicit: a uniform lamina has mass throughout its area; the particles are concentrated at vertices.

**Notice:** Reflection symmetry about the centre makes opposite mass contributions cancel for a uniform rod, ring, disc, sphere, and the stated thick rods. For the uniform triangular lamina, each family of parallel strips places its CM on a median, so the CM lies at the medians’ concurrence. The conclusion depends on the mass distribution, not just the outline.

**Ask while playing:** “The triangle outline is unchanged; why do the filled sheet and three unequal corner particles have different centres of mass?”

## Phone notes

- Target a 390 px viewport; use one SVG per panel with a `viewBox` and `width:100%`, keeping all text inside it. SVG labels must be at least 12 px, never overlap, and use leader lines or repositioning near endpoints.
- Make slider rows full width, buttons at least 44 px high, and use output text so values remain legible without relying on colour. Use colours consistently for particles, x/y contributions and CM, with labels/shapes as redundant cues.
- Avoid horizontal layout that squeezes the drawing: stack controls below the SVG and let the formula wrap or scroll inside its own container. Keep both dimensions of the triangle legible at phone size.
- Toolkit reports that the earlier **centre-of-mass explorer worked after one fix round**; use the proven responsive SVG plus sliders pattern, but inspect for marker/label collision at extreme slider values. The toolkit also flags sub-12 px/overlapping SVG labels and Unicode combining vector arrows failing on phones. Use KaTeX `\vec{r}` or bold vector notation, never combining-arrow Unicode.

## Recommendation

Use **Option 1** as the main interactive lab: it makes the weighted-average rule visible, covers both 1D and 2D coordinates, and can directly distinguish point masses from the later lamina result. Pair it with **Option 3** so students see why symmetry locates the CM and why a filled uniform triangle differs from unequal vertex particles. Option 2 is a strong compact visual for the discrete-to-continuous transition if the page has room; it should not displace the first two.
