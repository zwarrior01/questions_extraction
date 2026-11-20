# 06 · Applications of elastic behaviour

**Goal.** Have the student identify what limits a design before calculating. The bank asks for cable area or breaking force (B105–106, S043–044), strain in a hollow support (B107, S045), sag ratios and stability judgements (B108–109, S046–047), and a mountain-height estimate with its physical justification (B111–112, S048–049).

## Teaching order and pictures

1. **Follow the load through a cable.** Draw a stationary load with $W=mg$ down and tension up. Enlarge a rope cross-section and shade the metal strands. For a safety factor $n$ specified on yield, mark working stress $\le\sigma_y/n$. Hence $A_{\min}=nW/\sigma_y$. Contrast the question about first permanent deformation with one explicitly supplying breaking stress, for which $F_b=\sigma_b A$.
2. **Reverse the load in short supports.** Draw a level platform with equally spaced identical legs and a centred load shared equally. Enlarge one annular section, label outer and inner diameters $D,d$ and shade only the ring. Use $A=\pi(D^2-d^2)/4$, the force in one leg and $|\epsilon|=F/(AY)$. Beside it sketch a slender column bowing sideways. Compare a broad bearing end with a rounded end to show how load spreads at the support.
3. **Turn a ruler on edge.** Draw a rectangular beam on simple end supports, with a central downward point load $W$, span $\ell$ and centre deflection $\delta$ below the unloaded line. Add end views showing horizontal breadth $b$ and vertical depth $d$ before and after rotation. In small elastic bending, $\delta=W\ell^3/(4bd^3Y)$. Mark compressed upper fibres, neutral axis and stretched lower fibres. Alongside, draw an I-section to the same outer dimensions, label flanges and web. Explain why material far from the neutral axis resists bending and the web carries shear. For a scaling graph put $d$ horizontally and $\delta$ vertically, with other quantities fixed. Draw a positive, decreasing inverse-cube curve.
4. **Let the structure supply its own weight.** Sketch a mountain with free sides. Mark height $h$, a downward overburden arrow, and normal and tangential components on a sloping internal plane near the base. Use $\rho gh$ as the stress scale, then estimate $h_{\max}\sim\tau_{\rm crit}/(\rho g)$. The free sides and directional loading explain why the rock can shear and flow.

## Doubts to elicit

- “A bigger safety factor gives me a bigger permitted stress?” Put the material threshold above the working stress on one scale. A larger specified margin requires more load-bearing area.
- “A shorter piece of the same wire needs more force to snap?” Compare $F_b$ at the same section and breaking stress under uniform tension. Length affects extension. Ideal undamaged pieces have equal breaking loads.
- “Can I keep making a beam deeper and thinner?” Give students the sag formula, then point to the separate sketch of sideways instability. A smaller calculated vertical deflection alone cannot settle buckling. Discuss distributed column ends in the textbook comparison only.
- “Is mountain pressure just like pressure in a liquid?” Ask the student to identify the exposed sides and the component that can cause sliding. Use the rock’s critical shear strength in this estimate.

## Worked sequence

1. **Size a stranded cable.** Lift 720 kg at rest, ignore cable weight, take $g=10$ m/s², yield strength 180 MPa and safety factor 3. Allowed stress is **60 MPa** and minimum metal area **120 mm²**. With equal load sharing and 25 mm² of metal per strand, round up to **5 strands**.
2. **Share a load before using a modulus.** Three identical short hollow posts equally support 12 kN. Each has $D=40$ mm, $d=24$ mm and $Y=100$ GPa. Area per post is **$256\pi$ mm²**, compressive stress magnitude **4.97 MPa**, signed axial strain **$-4.97\times10^{-5}$**.
3. **Predict, then rotate.** A 1.2 m span carries 400 N centrally. Use $Y=100$ GPa, breadth 40 mm and vertical depth 60 mm. Sag is **0.20 mm**. Rotate the section through a right angle. The new sag is **0.45 mm**, a factor **2.25**. Ask students to get the ratio by cancelling common factors before substituting SI values.
4. **Scale a mountain.** Take $\tau_{\rm crit}=108$ MPa, $\rho=3{,}000$ kg/m³ and $g=6$ m/s². The estimate gives **6 km**. Doubling local gravity for the same rock gives **3 km**. Label both as order-of-magnitude estimates.

**Exit check.** (i) Double the safety factor for the same load and material. Minimum metal area? **Doubles.** (ii) Cut an undamaged uniform wire into unequal lengths. Which has the larger ideal breaking force? **Equal.** (iii) Double only the span at unchanged central load. Sag factor? **8.** (iv) Which failure mode can pre-empt crushing in a slender column? **Buckling.** (v) Which rock property sets the height scale here? **Critical shearing stress.**

**Keep short.** State the support and load assumptions beside the beam formula. Omit Euler-load derivations, structural design codes and detailed geology.
