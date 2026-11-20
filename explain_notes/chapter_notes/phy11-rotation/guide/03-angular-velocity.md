# 03 · Vector product and angular velocity
*NCERT 6.5–6.6*

**Goal and question types.** Train students to get a cross product’s sign and direction, turn rpm into angular speed, and find a point’s velocity or acceleration about a fixed axis. Include an off-axis position vector and a slowing rotor.

**Teaching order.** Begin with two dots at different radii on a turntable. Ask which makes a turn first and which covers more ground. Use a curved arrow for rotation sense and a right thumb for its axial direction. Introduce `|A × B| = AB sin θ` with the angle between the tail-to-tail vectors. Curl from the first to the second through the smaller angle. Cover perpendicularity, reversal of order, distributivity and the cyclic unit-vector products starting with `i × j = k`. Return to the dots. In radians, arc length is `s = r⊥θ`. Define signed `ω = dθ/dt` and `α = dω/dt` about the selected positive axis. For a fixed axis, choose an origin on it and use `v = ω × r`. Distinguish tangential acceleration `αr⊥` (signed along the positive tangent) from inward acceleration of magnitude `ω²r⊥`.

**Doubts to voice.**

- “The right thumb points along the way the dot moves?” Put the thumb on the axle. Find the dot’s instantaneous velocity by crossing the axle vector into the radius vector.
- “The radius vector is longer if I pick an origin lower down the axle. Does the speed change?” Split the vector into axial and perpendicular parts. Crossing with the axial part gives zero.
- “Negative angular acceleration means clockwise motion?” Fix a viewing side and choose counterclockwise positive. A counterclockwise rotor that slows has positive ω and negative α.

**Phone pictures.** Give a top-view dial with two labelled radii, equal angle sweeps and tangent arrows scaled by radius. Include a dot/cross legend for out of/into the screen. Under it use a small side view with the on-axis origin, point P, slant vector r, axial offset and shortest distance r⊥. Use distinct arrow styles for vectors and construction lines.

**Worked sequence for the writer.**

1. Take 3 units along +x crossed with 4 along +y. Use the right hand and `sin 90°` to get 12 product units along +z. Reverse the order to get a z component of −12.
2. At 120 rpm counterclockwise viewed from +z, `ω = 120(2π)/60 = 4π rad/s`. A dot 0.25 m from the axle has speed π m/s. At the rightmost point its velocity points up the page in the top view.
3. **JEE twist.** Give `ω = 5k rad/s`, `α = −2k rad/s²` and `r = 3i + 4k m`. Expand the cross product to get `v = 15j m/s`. At that instant the tangential acceleration is `−6j m/s²` and the centripetal part is `−75i m/s²`. Show which part survives if the motor holds ω constant.

**Exam move and quick check.** Use cyclic order for the sign and the perpendicular projection for the magnitude. Multiplying by angular speed requires radians per unit time.

- For nonzero antiparallel vectors, cross-product magnitude? **Zero.**
- At 30 rpm, time for one turn? **2 s.**
- Double the perpendicular distance at the same angular velocity. What happens to speed and inward acceleration magnitude? **Both double.**
- With ω along +z, a dot on the +y axis moves which way? **−x.**

**Scope.** Keep determinants optional. Leave out general three-dimensional rotation composition and moving-axis kinematics.
