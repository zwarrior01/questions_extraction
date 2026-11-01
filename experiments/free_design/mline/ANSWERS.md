# Motion in a Straight Line — independent answer ledger

All 26 supplied questions are covered. No answer key, API or database was consulted. Original question text and options are retained verbatim in the page bundle.

**Disposition:** 19 worked entries; 4 fully held (3.1, 3.2, 3.8, 3.12); 2 conditional results (3.18, 3.24); 1 partial hold (3.23(e)). A conditional calculation is not an unconditional source answer.

**Conventions:** option letters are (a), (b), … in the supplied order. Multi-select answers list every selected letter. Plots labelled schematic or normalized do not supply new physical data. Approximate numbers are marked as such.

| Question | Answer / disposition | One-line idea | Tool or figure |
| --- | --- | --- | --- |
| 3.1 | Held — graph choices are missing. | Zero average velocity means zero net displacement. | Native MathML + written reasoning |
| 3.2 | Held — acceleration is not specified. | Position, velocity and acceleration answer different questions. | Native MathML + written reasoning |
| 3.3 | (b) $-v_0T<x<v_0T$ | Speed limits path length; displacement can have either sign. | Native MathML + written reasoning |
| 3.4 | (c) $\bar v=\dfrac{2V_1V_2}{V_1+V_2}$ | Add the two travel times before averaging speed. | Native MathML + written reasoning |
| 3.5 | (b) 8 m | Split the journey at the turning point. | `mline_lab`, mode `turn`; shared `QXEqMotion` arithmetic |
| 3.6 | (c) $t=\dfrac{t_1t_2}{t_1+t_2}$ | Convert each time into a speed over the same escalator length. | Native MathML + written reasoning |
| 3.7 | (a), (c), (d) | A straight graph means a constant rate of change of its vertical quantity. | `mline_lab`, mode `linear` |
| 3.8 | Held — the graph description is insufficient. | Slope gives velocity; change of slope gives acceleration. | Native MathML + written reasoning |
| 3.9 | (a), (d) | A non-negative velocity may touch zero without changing sign. | `mline_lab`, mode `pause` |
| 3.10 | (a), (c), (d) | A restoring force is strongest farthest from equilibrium. | `mline_lab`, mode `spring` |
| 3.11 | (b), (c), (d) | Add the train’s velocity before deciding whether direction changes. | `mline_lab`, mode `train` |
| 3.12 | Held — the four matching graphs are missing. | Read each graph as three tests: x, dx/dt and d²x/dt². | Native MathML + written reasoning |
| 3.13 | Zero before and after contact; a positive pulse during contact. | The bat changes velocity during contact only. | `mline_lab`, mode `pulse` |
| 3.14 | (a) $x=L(\omega t-\sin\omega t)$; (b) $x=A\sin\omega t$. | A stop can be a pause or a turning point. | `mline_lab`, mode `pause` |
| 3.15 | Example: $x=10-4t+t^2$ m at t = 0 s. | Choose an origin, then give a concrete instant. | `mline_lab`, mode `signs` |
| 3.16 | $v_{\mathrm{terminal}}=g/b$ | Constant velocity means acceleration has reached zero. | Native MathML + written reasoning |
| 3.17 | v–t: slope −g between upward jumps. a–t: −g between positive impact spikes. | Gravity acts between impacts; the ground changes velocity at impacts. | `mline_lab`, mode `bounces` |
| 3.18 | Conditional on γ > 0: starts at x = 0 with v = x₀γ; limiting values need care. | Differentiate the exponential, then distinguish extrema from limiting bounds. | `mline_lab`, mode `decay` |
| 3.19 | As printed: distance $72000/1501$ km; displacement $36/1501$ km toward car 2. | Find meeting time once; the bird’s many reversals do not matter. | Native MathML + written reasoning |
| 3.20 | Yes: range to the lower roof level is $27/\sqrt5\approx12.07$ m > 10 m. | Find the fall time and use it in the horizontal motion. | `mline_lab`, mode `jump` |
| 3.21 | Relative speed = 40 m/s, constant while both balls are in free flight. | Subtract velocities before inserting a time. | `mline_lab`, mode `relative` |
| 3.22 | $v=v_0(1-x/x_0)$; $a=-(v_0^2/x_0)(1-x/x_0)$. | Use the chain rule: a = v dv/dx. | `mline_lab`, mode `vx` |
| 3.23 | (a) 100√2 m/s = 360√2 km/h; (b) ≈4.74 × 10⁻³ kg m/s; (c) ≈2.83 × 10⁻⁵ s; (d) ≈168 N; (e) ≈5.3 × 10⁴ N only for simultaneous contact of one estimated layer; mean force held. | Carry the idealized assumptions through the momentum and contact-time estimates. | Native MathML + written reasoning |
| 3.24 | Held as an unconditional safety distance. With uniform maximum braking: loss of gap = 1.25 m. | Find maximum loss of gap, not just final stopping distances. | `mline_lab`, mode `brake`; shared `QXEqMotion` arithmetic |
| 3.25 | (a) 1.5 s per cycle; (b) 2.25 s from start; (c) one-sided \|a\| → 6 m/s²; (d) about 3.326 cycles. | Integrate velocity within each phase, and carry the net height into the next cycle. | `mline_lab`, mode `monkey` |
| 3.26 | $u_1=2\sqrt{10g}$, $u_2=\sqrt{10g}$ m/s; delay $\tau=\sqrt{10/g}$ s (SI). | The earlier ball must lose just enough velocity before the second launch. | Native MathML + written reasoning |

## Holds and source-sensitive interpretations

- **3.1:** Fig. 3.1 supplies only axis names; the four curves needed to choose (a)–(d) are absent.
- **3.2:** The lift is descending, but the stem does not say it slows to stop at floor 4; a cannot be signed uniquely.
- **3.8:** Fig. 3.3 is absent; its prose summary does not determine the slopes, curvatures and heights required by the options.
- **3.12:** The actual curves in Fig. 3.1 are not supplied, so the four graph labels cannot be matched.
- **3.18:** The stem omits γ > 0; the requested monotonicity needs it, and several requested extrema are only limits.
- **3.23:** Part (e) gives only lateral drop spacing; mean umbrella force needs arrival rate or vertical spacing. The simultaneous-layer estimate is explicitly conditional.
- **3.24:** Minimum stopping times do not determine deceleration profiles; the numerical gap needs a uniform-braking assumption.
- **3.19, not silently corrected:** the source says 18 **m/h**. The literal answer is 72000/1501 km travelled and +36/1501 km displacement. If a source correction changes it to 18 km/h, the answer changes to 28.8 km and +14.4 km. Both are explicitly distinguished.
- **3.25:** average velocity is measured from the original start. At open-interval boundaries, acceleration has one-sided limits, not an assigned derivative. The arrival is during the fourth climb, at 19.9587470834 s = 3.3264578472 six-second cycles.
- **3.26:** g is left symbolic. The positive gap is first-ball height minus second-ball height; g = 10 m/s² is an explicitly optional numerical example.

## Derivations

### 3.1 — Return to the starting position

**Result:** Held — graph choices are missing.

**Idea:** Zero average velocity means zero net displacement.

**Use the endpoints.** $\bar v=[x(T)-x(0)]/T$. For $T>0$, this is zero exactly when $x(T)=x(0)$.

**What to look for.** Draw a horizontal line through the starting point. A later intersection with the same curve gives a suitable T. Crossing x = 0 is not enough unless x(0) = 0.

**Carry forward:** Compare the two positions, not the total length of the journey.

### 3.2 — Three signs, three separate questions

**Result:** Held — acceleration is not specified.

**Idea:** Position, velocity and acceleration answer different questions.

**Locate the lift.** It is above the ground, so x > 0. It is travelling down, so v < 0.

**Ask whether it is slowing down.** If it brakes to stop at floor 4, a > 0 and option (c) follows. If it is still speeding up downward, a < 0 and (b) follows. Constant downward speed gives a = 0.

**Keep the missing condition visible.** “Just about to reach” a floor does not explicitly say it is braking or stopping. The wording alone does not fix the sign of a.

**Carry forward:** Acceleration tells you how velocity changes, not which way the object travels.

### 3.3 — A speed bound becomes a displacement bound

**Result:** (b) $-v_0T<x<v_0T$

**Idea:** Speed limits path length; displacement can have either sign.

**Separate speed from signed velocity.** Write the signed velocity as u. The given speed is $|u|<v_0$.

**Accumulate the motion.** For an ordinary physical trajectory over $T>0$, $|\Delta x|\leq\int_0^T|u|\,dt<v_0T$. Here x in the options means displacement.

**Keep direction free.** A particle may move left, speed up, slow down or reverse while staying within the speed bound.

**Option check:**

- (a) Leftward motion gives negative displacement.
- (b) Correct: the magnitude cannot reach the path-length bound.
- (c) Acceleration may be positive, negative or zero.
- (d) Speed may reach zero and the particle may turn.

**Carry forward:** A bound on speed does not fix the signs of displacement or acceleration.

### 3.4 — Equal distances do not mean equal times

**Result:** (c) $\bar v=\dfrac{2V_1V_2}{V_1+V_2}$

**Idea:** Add the two travel times before averaging speed.

**Split the distance.** Each leg has length $L/2$. With positive speeds, $t_1=L/(2V_1)$ and $t_2=L/(2V_2)$.

**Use the definition.** $\bar v=L/(t_1+t_2)=L/[L/(2V_1)+L/(2V_2)]$.

**Cancel the common distance.** $\bar v=2V_1V_2/(V_1+V_2)$. The slower leg takes longer and therefore weighs more heavily.

**Option check:**

- (a) This applies to equal times, not equal distances.
- (b) Numerator and denominator both have speed units; their ratio is not a speed.
- (c) Correct: total distance divided by total time.
- (d) Its dimensions are time, not speed.

**Carry forward:** Equal distances → harmonic mean. Equal times → arithmetic mean.

### 3.5 — A round trip has two different totals

**Result:** (b) 8 m

**Idea:** Split the journey at the turning point.

**Find the turn.** $x=(t-2)^2$ gives $v=2(t-2)$. Velocity changes from negative to positive at t = 2 s.

**Read three positions.** $x(0)=4$ m, $x(2)=0$ m, $x(4)=4$ m. The particle goes from 4 to 0 and back to 4.

**Add path lengths.** Distance $=|0-4|+|4-0|=8$ m. Displacement $=4-4=0$ m.

**Option check:**

- (a) 4 m counts only one leg.
- (b) Correct: 4 m out and 4 m back.
- (c), (d) Neither follows from the two path lengths.

**Carry forward:** Whenever velocity changes sign, split the distance calculation there.

### 3.6 — Two upward speeds add

**Result:** (c) $t=\dfrac{t_1t_2}{t_1+t_2}$

**Idea:** Convert each time into a speed over the same escalator length.

**Name one shared length.** Let the escalator length be L. Her walking speed relative to the steps is $L/t_1$. The steps move upward at $L/t_2$.

**Change to the ground frame.** Assuming the same walking pace, her ground speed is $L/t_1+L/t_2$.

**Divide distance by the combined speed.** $t=L/(L/t_1+L/t_2)=t_1t_2/(t_1+t_2)$. It is less than either time alone.

**Option check:**

- (a) An average of the times cannot be quicker than both.
- (b) A difference of speeds would describe opposing motions.
- (c) Correct for upward steps and an unchanged walking pace.
- (d) This could be zero or negative, so cannot be the general travel time.

**Carry forward:** Add speeds in the same direction; never add the corresponding travel times.

### 3.7 — A rising straight line: what could its axes mean?

**Result:** (a), (c), (d)

**Idea:** A straight graph means a constant rate of change of its vertical quantity.

**Model / source note:** Reconstructed from the supplied positive-slope description; no intercept or numerical scale is inferred.

**Read the supplied shape.** The figure note specifies a straight line of positive slope, A against B. Its intercept is not supplied; the drawing below is schematic.

**Try B = time.** Then A can be displacement during uniform motion: x = x₀ + vt with v > 0. Or A can be velocity during uniform acceleration: v = u + at with a > 0.

**Reject a constant velocity on a sloping line.** Uniform motion has constant velocity. A velocity–time graph for that case would be horizontal.

**Option check:**

- (a) Yes: time is a consistent horizontal variable.
- (b) No: uniform velocity would give constant A.
- (c) Yes: displacement grows linearly in uniform motion.
- (d) Yes: velocity grows linearly under constant positive acceleration.

**Carry forward:** Interpret the axis labels before interpreting the slope.

### 3.8 — A curve needs its actual shape

**Result:** Held — the graph description is insufficient.

**Idea:** Slope gives velocity; change of slope gives acceleration.

**What the choices require.** Rest requires a horizontal tangent. Positive acceleration requires concave-up curvature. Average velocity uses endpoint heights. Comparing speeds requires comparing absolute slopes.

**Why the note cannot decide.** The note names A–E and a rough rise/fall, but does not fix the tangent at t = 0, the curvature at B or C, the endpoint heights, or the slopes at D and E.

**Carry forward:** A point’s height, slope and curvature are three different pieces of information.

### 3.9 — Stops without turning back

**Result:** (a), (d)

**Idea:** A non-negative velocity may touch zero without changing sign.

**Differentiate once, then twice.** $v=1-\cos t$ and $a=\sin t$. Therefore $0\leq v\leq2$.

**Find the stops.** $v=0$ at $t=2\pi n$. For positive integer n these are counterexamples to “v > 0 for all t > 0”. The sign never becomes negative.

**Show position is strictly positive.** $x(t)=\int_0^t(1-\cos s)\,ds$. For every t > 0, the integrand is non-negative and positive over part of the interval, so x(t) > 0.

**Check acceleration.** $\sin t$ changes sign; for example a < 0 between $\pi$ and $2\pi$.

**Option check:**

- (a) True: accumulated displacement is strictly positive after starting.
- (b) False: v = 0 at positive multiples of 2π.
- (c) False: sin t changes sign.
- (d) True, including both endpoints 0 and 2.

**Carry forward:** Touching v = 0 does not imply reversal. Look for a sign change.

### 3.10 — The ends trade speed for acceleration

**Result:** (a), (c), (d)

**Idea:** A restoring force is strongest farthest from equilibrium.

**Model / source note:** Ideal undamped oscillation about equilibrium; displacement here means displacement from equilibrium.

**Use the ideal spring model.** Measure x from equilibrium. For an undamped Hooke-law spring, $a=-\omega^2x$. Thus |a| is largest at the ends and zero at equilibrium.

**Track energy.** $v^2=\omega^2(A^2-x^2)$. Speed is largest at x = 0 and zero at x = ±A.

**Connect the endpoints.** The mass starts from a stretched extreme at rest. Every later minimum of speed is another extreme of displacement from equilibrium.

**Option check:**

- (a) True: the initial stretch is an extreme.
- (b) False: acceleration is zero at equilibrium.
- (c) True: potential energy is smallest there.
- (d) True for the ideal oscillation: minimum speed is zero at an extreme.

**Carry forward:** At equilibrium: maximum speed, zero acceleration. At an extreme: zero speed, maximum |acceleration|.

### 3.11 — The ball reverses in the train, not on the ground

**Result:** (b), (c), (d)

**Idea:** Add the train’s velocity before deciding whether direction changes.

**Transform velocities.** In the train, the ball has velocities +1 and −1 m/s. On the ground they become +11 and +9 m/s. Both point forward.

**Count a complete cycle.** Each 10 m crossing lasts 10 s in the train. Every 20 s contains 10 s at each ground speed, including intervals that start midway through a crossing.

**Average and compare acceleration.** Average ground speed $=(11\times10+9\times10)/20=10$ m/s. Adding the constant 10 m/s does not change dv/dt, including collision impulses in the ideal limit.

**Option check:**

- (a) False: both ground velocities are positive.
- (b) True: 11 switches to 9, and back, at each 10 s crossing.
- (c) True: any full 20 s period has the same integral of speed.
- (d) True: the two frames have zero relative acceleration.

**Carry forward:** Constant-velocity frames disagree on velocity but agree on acceleration.

### 3.12 — Match height, slope and curvature separately

**Result:** Held — the four matching graphs are missing.

**Idea:** Read each graph as three tests: x, dx/dt and d²x/dt².

**Translate the descriptions.** (i) Rising and concave down. (ii) Above x = 0 with a horizontal tangent somewhere and zero curvature somewhere. (iii) Crosses x = 0 at a positive time. (iv) Falling and concave up.

**Keep graph labels unassigned.** These tests describe the required shapes, but Fig. 3.1 is needed to attach each test to (a), (b), (c) or (d).

**Carry forward:** Zero displacement x = 0 and zero velocity dx/dt = 0 are not the same condition.

### 3.13 — A short positive acceleration pulse

**Result:** Zero before and after contact; a positive pulse during contact.

**Idea:** The bat changes velocity during contact only.

**Model / source note:** Schematic pulse, not a measured force profile; other forces are neglected during the short collision.

**Choose the sign first.** Backward is positive. The incoming velocity is negative; the outgoing velocity is positive. Their difference Δv is positive.

**Sketch the contact.** Before and after the short hit, the stated uniform motion has a = 0. During contact the bat supplies a short positive acceleration pulse. Its precise shape and duration are not given.

**Read the area.** $\int a\,dt=v_{\mathrm{out}}-v_{\mathrm{in}}>0$. A taller, narrower pulse can give the same velocity change.

**Carry forward:** The area under a–t is the change in velocity.

### 3.14 — Two kinds of momentary rest

**Result:** (a) $x=L(\omega t-\sin\omega t)$; (b) $x=A\sin\omega t$.

**Idea:** A stop can be a pause or a turning point.

**Model / source note:** The visual shows case (a) in units L = ω = 1; these are illustrative scales, not given data.

**Pause, then move forward.** With L, ω > 0, $v=L\omega(1-\cos\omega t)\geq0$. It is zero at $t=2\pi n/\omega$, but never negative. This is a purely one-dimensional example.

**Stop, then reverse.** For A, ω > 0, $v=A\omega\cos\omega t$. Initially it is positive, reaches zero at $\pi/(2\omega)$, then becomes negative. A mass on an ideal spring is a physical example.

**Repeat.** Both velocities are periodic. The first repeatedly pauses during forward motion; the second repeatedly reverses direction.

**Carry forward:** To tell a pause from a turn, inspect velocity on both sides of zero.

### 3.15 — On the right, moving left, slowing down

**Result:** Example: $x=10-4t+t^2$ m at t = 0 s.

**Idea:** Choose an origin, then give a concrete instant.

**Locate it.** At t = 0, the particle is 10 m to the right of the origin: x = +10 m.

**Differentiate.** $v=-4+2t$ m/s, so v = −4 m/s initially. Also $a=+2$ m/s².

**Describe the motion.** A car on the positive side of the origin, travelling toward the origin while braking, has exactly these signs.

**Carry forward:** Opposite signs of v and a mean slowing down at that instant.

### 3.16 — Terminal speed is a balance

**Result:** $v_{\mathrm{terminal}}=g/b$

**Idea:** Constant velocity means acceleration has reached zero.

**Take downward as positive.** The model is $a=g-bv$, with b > 0 for resistance opposing the fall.

**Set the acceleration to zero.** $0=g-bv_{\mathrm{terminal}}$, hence $v_{\mathrm{terminal}}=g/b$.

**Check the units and stability.** b has units s⁻¹, so g/b is a speed. Below this speed a > 0; above it a < 0, pushing the speed back toward the balance.

**Carry forward:** Terminal speed does not mean gravity disappears; the net acceleration vanishes.

### 3.17 — Sloping velocity, impulsive acceleration

**Result:** v–t: slope −g between upward jumps. a–t: −g between positive impact spikes.

**Idea:** Gravity acts between impacts; the ground changes velocity at impacts.

**Model / source note:** The source note supplies decreasing bounce arcs. The illustration uses a sample restitution ratio, not measured times or heights; spike area represents Δv, not a finite spike height.

**Start with the drop.** Up is positive. The ball begins with v = 0 and then v becomes negative with slope −g.

**Mark each bounce.** Just before contact v < 0; just after, v > 0. Draw a vertical upward jump in the ideal instantaneous-impact v–t graph. Lower bounce heights mean smaller rebound speeds and shorter airborne intervals.

**Differentiate the velocity graph.** In the air a = −g. Each jump gives a positive impulse in acceleration. A real contact gives a very large but finite positive pulse, not an ordinary finite value at a mathematical instant.

**Carry forward:** A sudden jump in velocity belongs to a collision; it is not a segment of free fall.

### 3.18 — Approaching a limit is not reaching it

**Result:** Conditional on γ > 0: starts at x = 0 with v = x₀γ; limiting values need care.

**Idea:** Differentiate the exponential, then distinguish extrema from limiting bounds.

**Model / source note:** Visual and bounded ranges are conditional on γ > 0; normalized axes use x₀ and γ.

**Derive before assuming a sign.** $x(0)=0$, $v=x_0\gamma e^{-\gamma t}$ and $a=-x_0\gamma^2e^{-\gamma t}$. Thus $v(0)=x_0\gamma$.

**For the intended decay γ > 0.** $0\leq x<x_0$, $0<v\leq x_0\gamma$, and $-x_0\gamma^2\leq a<0$. At t = 0, x has its minimum, v its maximum and a its minimum.

**Name the unattained limits.** As t → ∞, x → x₀, v → 0 and a → 0. On finite t ≥ 0 there is no maximum of x, no minimum of v, and no maximum of a; those are a supremum or infimum.

**Check monotonicity and the missing condition.** For γ > 0, $x\prime=v>0$, $v\prime=a<0$, and $a\prime=x_0\gamma^3e^{-\gamma t}>0$. For γ = 0 all are zero. For γ < 0, x, v and a all decrease without bound.

**Carry forward:** Use “approaches” for an asymptote. Do not call an unattained bound a finite-time maximum.

### 3.19 — Let the cars decide the clock

**Result:** As printed: distance $72000/1501$ km; displacement $36/1501$ km toward car 2.

**Idea:** Find meeting time once; the bird’s many reversals do not matter.

**Model / source note:** Unusual source unit: 18 m/h. Literal and possible corrected-unit results are kept separate.

**Respect the printed units.** The first speed is 18 m/h, which is 0.018 km/h. The second is 27 km/h. No unit has been silently corrected.

**Find the meeting time.** $T=36/(27+0.018)=2000/1501$ h. The bird flies until the cars meet, with negligible turning time.

**Find distance and displacement separately.** Distance $=36T=72000/1501$ km. The meeting point measured from the first car’s start is $0.018T=36/1501$ km; that is the bird’s displacement toward car 2.

**If the first speed was intended to be 18 km/h.** Then T = 36/45 = 0.8 h, bird distance = 28.8 km, and displacement = +14.4 km. This alternative needs a source correction; it is not the answer to the printed units.

**Carry forward:** Total distance uses the bird’s speed and the meeting time. Displacement uses the meeting point.

### 3.20 — One clock for horizontal and vertical motion

**Result:** Yes: range to the lower roof level is $27/\sqrt5\approx12.07$ m > 10 m.

**Idea:** Find the fall time and use it in the horizontal motion.

**Model / source note:** Ideal projectile model: no air resistance, level roofs, and the lower roof extends to the landing point.

**Use the 9 m drop.** With zero initial vertical velocity, $9=\frac{1}{2}(10)t^2$, so $t=3/\sqrt5$ s.

**Advance horizontally during the same time.** $x=9t=27/\sqrt5$ m. Since $x^2=729/5>100$, the range exceeds 10 m.

**Check the near edge.** At x = 10 m, t = 10/9 s and the fall is $5(10/9)^2=500/81$ m < 9 m. He clears the near edge and reaches roof level about 2.07 m beyond it.

**Carry forward:** The two components have different equations but share the same elapsed time.

### 3.21 — Gravity cancels in the relative motion

**Result:** Relative speed = 40 m/s, constant while both balls are in free flight.

**Idea:** Subtract velocities before inserting a time.

**Use upward as positive.** For the dropped ball, $v_1=-gt$. For the upward-thrown ball, $v_2=40-gt$.

**Subtract.** $v_2-v_1=40$ m/s. The relative acceleration is $(-g)-(-g)=0$.

**Respect the interval.** The separation decreases as 45 − 40t until they first meet, at t = 45/40 = 1.125 s. If they pass without colliding, their relative speed remains 40 m/s while both remain in free fall; impacts require a new model.

**Carry forward:** Equal accelerations disappear when you subtract two equations of motion.

### 3.22 — A v–x slope is not acceleration

**Result:** $v=v_0(1-x/x_0)$; $a=-(v_0^2/x_0)(1-x/x_0)$.

**Idea:** Use the chain rule: a = v dv/dx.

**Model / source note:** The supplied intercepts determine these normalized graphs; no numerical values for v₀ or x₀ are assumed.

**Read the straight-line equation.** The intercepts are (0, v₀) and (x₀, 0), so $v=v_0-(v_0/x_0)x$.

**Convert the derivative.** $a=dv/dt=(dv/dx)(dx/dt)=v(-v_0/x_0)$.

**Draw a against x.** $a=(v_0^2/x_0^2)x-v_0^2/x_0$. It is a rising straight line from $-v_0^2/x_0$ at x = 0 to 0 at x = x₀. For positive v₀, x₀ the latter is approached asymptotically in time.

**Carry forward:** Check the horizontal axis: dv/dt is acceleration; dv/dx must be multiplied by v.

### 3.23 — A very fast drop — and the limits of an estimate

**Result:** Parts (a)–(d) estimated below. Part (e): conditional snapshot estimate; mean force held.

**Idea:** Carry the idealized assumptions through the momentum and contact-time estimates.

**Model / source note:** Estimates use spherical water drops, density 1000 kg/m³, free fall without drag, and stopping rather than rebounding.

**(a) Fall from 1 km.** Ignoring air resistance, $v=\sqrt{2gh}=100\sqrt2\approx141.4$ m/s. Multiply by 3.6: $360\sqrt2\approx509.1$ km/h. Real raindrops are slowed strongly by air.

**(b) Estimate the mass and momentum.** Use a spherical drop of diameter d = 0.004 m and water density ρ = 1000 kg/m³. $m=\rho\pi d^3/6\approx3.35\times10^{-5}$ kg. Then $p=mv\approx4.74\times10^{-3}$ kg m/s.

**(c) Estimate the flattening time.** One common order-of-magnitude model is $\Delta t\sim d/v\approx2.83\times10^{-5}$ s. A different stopping profile changes a factor of order one.

**(d) Estimate one drop’s contact force.** For a drop brought to rest, $F\sim p/\Delta t=mv^2/d\approx1.68\times10^2$ N. This is a very short contact force, not a sustained load.

**(e) State the missing rain model.** Using one simultaneous layer with lateral spacing ℓ = 0.05 m, $N\sim\pi(0.5)^2/\ell^2=100\pi\approx314$ drops. The simultaneous-contact estimate is $NF\sim5.3\times10^4$ N, tens of thousands of newtons.

**Do not turn a snapshot into an average.** Lateral spacing alone does not fix how many drops arrive per second or how their tiny contact intervals overlap. A mean force needs arrival rate R, giving F̄ = Rmv. That rate or an equivalent vertical spacing is absent.

**Carry forward:** A force estimate is incomplete until its averaging time and arrival model are clear.

### 3.24 — The closest approach happens before either vehicle stops

**Result:** Held as an unconditional safety distance. With uniform maximum braking: loss of gap = 1.25 m.

**Idea:** Find maximum loss of gap, not just final stopping distances.

**Model / source note:** Conditional model: uniform braking, exact response delay, pointwise bumper separation. The plotted gap starts at the limiting 1.25 m.

**Specify the model needed for a number.** Stopping times alone do not specify velocity histories. For the calculation below only, both drivers brake with constant maximum deceleration, and the car reacts after 0.5 s.

**Convert and compare.** 72 km/h = 20 m/s. Truck deceleration magnitude = 20/5 = 4 m/s². Car deceleration magnitude = 20/3 m/s² after reaction.

**Measure closure during reaction.** For $0\leq t\leq0.5$, the car travels 20t and the truck 20t − 2t². Gap lost $C=2t^2$, reaching 0.5 m at 0.5 s.

**Continue until speeds match.** For $0.5\leq t\leq3.5$, $C=2t^2-\frac{10}{3}(t-0.5)^2$. Its derivative vanishes when $4t-\frac{20}{3}(t-0.5)=0$, giving t = 1.25 s.

**Evaluate the maximum closure.** $C(1.25)=25/8-15/8=5/4$ m. Therefore the bumper gap must be greater than 1.25 m to avoid even touching in this model; equality just touches. It is not a practical road-safety recommendation.

**Why final distances mislead.** The car eventually travels 10 + 30 = 40 m while the truck travels 50 m. The gap grows by the end, yet it shrinks initially. A final-position comparison misses the transient risk.

**Carry forward:** For collisions, maximize relative displacement over time. Do not compare only endpoints.

### 3.25 — Climb, slip, then stop at the first arrival

**Result:** (a) 1.5 s per cycle; (b) 2.25 s from start; (c) one-sided |a| → 6 m/s²; (d) about 3.326 cycles.

**Idea:** Integrate velocity within each phase, and carry the net height into the next cycle.

**Model / source note:** In (b), average velocity means displacement divided by time since t = 0. In (c), switching instants require one-sided limits. Fractional cycles mean elapsed time divided by 6 s.

**(a) Maximize the climbing velocity.** Within a cycle use τ. For 0 < τ < 3, $v=6\tau-2\tau^2$, so $dv/d\tau=6-4\tau=0$ at τ = 1.5 s. The maximum is 4.5 m/s. Slipping velocities are negative.

**(b) Define average velocity from the original start.** On the first climb, $x=3t^2-\frac{2}{3}t^3$, so $\bar v=x/t=3t-\frac{2}{3}t^2$. Its maximum is at t = 9/4 s and equals 27/8 m/s.

**Check later times for (b).** After the first climb, the first slip has decreasing positive height and increasing time. Every completed cycle averages 4.5/6 = 0.75 m/s. A later partial-cycle average combines that with a within-cycle average no larger than 27/8, so cannot beat the first maximum.

**(c) Take one-sided acceleration values.** On the climb, $a=6-4\tau$. On the slip, $a=2\tau-9$. Thus |a| approaches 6 m/s² as τ → 0⁺ or 3⁻. At the switches the derivative is discontinuous, so acceleration is not defined there; 6 is a supremum on the stated open intervals.

**(d) Accumulate cycles without missing the top.** Climb height $=\int_0^3(6\tau-2\tau^2)d\tau=9$ m. Slip $=\int_3^6[-(\tau-3)(6-\tau)]d\tau=-4.5$ m. Each full cycle gains 4.5 m.

**Reach 20 m during the fourth climb.** Climb peaks are 9, 13.5, 18, 22.5 m. At t = 18 s the height is 13.5 m. Solve $3\tau^2-\frac{2}{3}\tau^3=6.5$ for 0 < τ < 3: τ ≈ 1.9587 s. First arrival is t ≈ 19.9587 s, or 3 + τ/6 ≈ 3.3265 cycles.

**Carry forward:** A repeated process can finish partway through its good phase, before the next loss occurs.

### 3.26 — A constant gap means equal velocities

**Result:** $u_1=2\sqrt{10g}$, $u_2=\sqrt{10g}$ m/s; delay $\tau=\sqrt{10/g}$ s (SI).

**Idea:** The earlier ball must lose just enough velocity before the second launch.

**Model / source note:** The signed gap is defined explicitly as first-ball height minus second-ball height. No numerical g is silently supplied.

**Define the sign and the delay.** Take upward as positive and the stated +15 m gap as y₁ − y₂, first ball minus second. Let the first launch velocity be u and the delay be τ.

**Use the constant gap.** For t ≥ τ, $v_1=u-gt$ and $v_2=u/2-g(t-\tau)$. Equality gives $u/2=g\tau$, so u = 2gτ > 0: the throws are upward.

**Use the height difference.** At the second launch, the first ball is above the launch point by $u\tau-\frac{1}{2}g\tau^2=\frac{3}{2}g\tau^2$. Since this remains 15 m, $g\tau^2=10$ m.

**Read off both launches.** $\tau=\sqrt{10/g}$ s and u = 2gτ. If g = 10 m/s², τ = 1 s, u₁ = 20 m/s, u₂ = 10 m/s. At t = 2 s their heights are 120 and 105 m: gap = 15 m.

**Keep g explicit.** The stem gives no numerical g. At g = 9.8 m/s², τ ≈ 1.0102 s, u₁ ≈ 19.7990 m/s and u₂ ≈ 9.8995 m/s. The 100 m building height locates the balls but cancels from their separation.

**Carry forward:** Different launch times can give the same later velocity when both objects share the same acceleration.

Testability: Node content/SVG checks, Python exact-physics checks, and Chromium/Playwright browser checks were run; direct file:// navigation was blocked by managed browser policy, so browser checks used only a loopback static server. Safari, Firefox, physical phones, screen readers, and real weak-connection performance were not tested.
