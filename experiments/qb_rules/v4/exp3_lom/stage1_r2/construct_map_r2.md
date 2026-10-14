# Laws of Motion construct map, revision r2 (2026-10-14)

Built by `build_r2.py` from the original `../stage1/construct_data.py` plus `corrections.py` and the executable operators in
`operators.py`. Every change is listed with its reason in `CHANGES.md`. The original files are unchanged.

Misconceptions: 155 total. By type: belief 87, procedure 55, slip 13. By form: statement 19, choice 16, value 113, diagram 7.

By status:
- executable; checked on a hand-worked case and over random valid situations: 109
- needs the statement bank (K7, not built): 19
- specified: the wrong option is named; needs an option set in Stage 2: 16
- needs the free-body-diagram capability (K8, not built): 7
- merged (same answer as another mistake): 2
- not usable as a distractor (see note): 1
- specified in words only: 1

## LOM-01 Inertia and the first law

**Skill.** Predict the motion of a body, or of an unattached object relative to a vehicle, when the net external force on it is zero or is suddenly removed; recognise mass as the measure of inertia.

**Intent.** Check that the student predicts motion from the first law instead of believing that motion needs a force.

**Must withhold (tested knowledge).** A body with zero net external force keeps a constant velocity: at rest it stays at rest, and if moving it keeps the same speed and direction; no force is needed to keep a body moving. When a vehicle or support accelerates, brakes or turns, an unattached object keeps its previous velocity, so relative to the vehicle it moves opposite to the vehicle's acceleration. The larger the mass, the larger the inertia.

**May state.** surfaces are frictionless or air resistance is negligible; the vehicle starts, brakes or turns suddenly; the object is not fixed to the vehicle

**Physical validity conditions.**
- the object is not attached to the vehicle and friction between them is negligible (or the object hangs freely)
- the vehicle's change of motion is sudden

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-01.0 | A moving body needs a continuing force along its motion and stops when that force is used up (impetus view). | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-01.1 | When a bus brakes, a forward force pushes the passengers forward. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |
| LOM-01.2 | A body moving at constant velocity must have a net force along its motion. | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-01.3 | Inertia depends on speed: a faster body has more inertia. | belief | statement | needs the statement bank (K7, not built) |  |  |

**Levels.** L1: identify the first law or inertia in a statement; L2: apply to one everyday situation; L3: predict motion relative to an accelerating or turning vehicle, or judge a two-statement link

**Exam relevance.** CBSE: high; NEET: medium (statements, assertion-reason); JEE Main: low; JEE Advanced: none

## LOM-02 Inertia and the first law

**Skill.** Infer an unknown force, or compare a force with the weight, from the state of motion along a straight line: constant velocity means zero net force; speeding up or slowing down fixes the direction of the net force.

**Intent.** Check that the student decides the direction of the net force from the ACCELERATION (speeding up or slowing down), not from the direction of the velocity.

**Must withhold (tested knowledge).** For motion along a straight line: zero acceleration requires zero net force even while the body moves, so a body moving at constant velocity has its forces balanced (for example, for a load rising at constant speed on a cable with air resistance negligible, tension = weight). The net force points along the acceleration; along a straight line the acceleration is along the velocity when the body speeds up and against it when it slows down, so the direction of the velocity alone does not decide the direction of the net force. (On a curved path, constant speed does not mean zero net force: see LOM-33.)

**May state.** the motion in words (rising at constant speed; moving down and slowing down); masses and the other forces; g = 10 m/s^2 or 9.8 m/s^2

**Physical validity conditions.**
- the motion is along a straight line
- for a downward acceleration its size is less than g
- air resistance is negligible unless it is given as a force

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-02.0 | A load moving up at constant speed needs a tension larger than its weight. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |
| LOM-02.1 | A body moving down and slowing down has a downward net force. | belief | value | executable; checked on a hand-worked case and over random valid situations | load moving down and slowing at |a|; cable tension: correct 600 N, this mistake gives 400 N |  |
| LOM-02.2 | At constant velocity the driving force must be slightly larger than the resistance. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |

**Levels.** L1: constant velocity means zero net force; L2: find the resistive force from a balance; L3: direction of the net force from 'speeding up / slowing down'; L4: rank the tension over several phases of one trip

**Exam relevance.** CBSE: medium; NEET: high; JEE Main: medium; JEE Advanced: low

## LOM-03 Momentum and the second law

**Skill.** Compute the acceleration of one body (or a force, or its mass) from F_net = ma, where the net force is the vector sum of all the forces on it.

**Intent.** Check that the student uses the NET force (vector sum of all forces) and the mass, not one applied force or the weight.

**Must withhold (tested knowledge).** a = F_net/m, where F_net is the vector sum of every external force on the body (applied forces, friction, weight and normal force where relevant), and the acceleration is along the net force, not along the velocity or the largest single force. Force in newtons, mass in kilograms.

**May state.** the magnitude and direction of each individual force; the mass; g; 'smooth surface'

**Physical validity conditions.**
- all forces on the body are given or determinable
- for a sliding body F exceeds the kinetic friction if a positive acceleration is asked
- for two non-parallel forces the angle between them is between 20 and 160 degrees, or adding magnitudes is too close to the key

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-03.0 | Uses the applied force instead of the net force. | procedure | value | executable; checked on a hand-worked case and over random valid situations | block sliding on a rough floor pulled by F; acceleration: correct 5 m/s^2, this mistake gives 7.5 m/s^2 |  |
| LOM-03.1 | Uses a weight in newtons, or kg-wt, as if it were the mass. | belief | value | executable; checked on a hand-worked case and over random valid situations | block sliding on a rough floor pulled by F; acceleration: correct 5 m/s^2, this mistake gives 0.5 m/s^2 |  |
| LOM-03.2 | Adds the magnitudes of non-parallel forces. | procedure | value | executable; checked on a hand-worked case and over random valid situations | two forces at angle phi on a smooth floor; acceleration: correct 5 m/s^2, this mistake gives 7 m/s^2 | close to the correct answer in 16% of valid situations (two forces at angle phi on a smooth floor; acceleration); the generator must avoid those situations |
| LOM-03.3 | The acceleration is along the velocity or along the largest force. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |

**Levels.** L1: one force; L2: two collinear forces including friction; L3: non-parallel forces by components, or an inverse unknown; L4: force from velocity given as a vector function of time

**Exam relevance.** CBSE: high; NEET: high; JEE Main: high; JEE Advanced: low (as a step)

## LOM-04 Momentum and the second law

**Skill.** Find the change in momentum, as a vector, when a body rebounds head-on, strikes a wall obliquely or turns through an angle.

**Intent.** Check that the student treats momentum change as a VECTOR difference (reversal, oblique bounce, turn).

**Must withhold (tested knowledge).** Delta p = m(v - u) is a vector difference: for a head-on reversal its magnitude is m(v + u); in an oblique bounce at the same speed only the component normal to the wall reverses, so |Delta p| = 2mu cos(alpha) with alpha measured from the normal; for a turn through angle theta at constant speed |Delta p| = 2mv sin(theta/2), directed along the bisector, inward.

**May state.** speeds before and after; the angle AND the line it is measured from (normal or wall surface); 'rebounds with the same speed'

**Physical validity conditions.**
- rebound speed not greater than the incoming speed unless energy is supplied
- oblique angle between 10 and 80 degrees and not 45 (sine and cosine coincide)
- angle of turn not 90 degrees when the half-angle error is used

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-04.0 | Subtracts speeds as scalars. | belief | value | executable; checked on a hand-worked case and over random valid situations | head-on rebound u -> v; |dp|: correct 8 kg m/s, this mistake gives 2 kg m/s |  |
| LOM-04.1 | Takes the component along the wall. | procedure | value | executable; checked on a hand-worked case and over random valid situations | oblique bounce, same speed, alpha from the normal; |dp|: correct 2 kg m/s, this mistake gives 3.46 kg m/s |  |
| LOM-04.2 | Forgets the factor 2. | slip | value | executable; checked on a hand-worked case and over random valid situations | oblique bounce, same speed, alpha from the normal; |dp|: correct 2 kg m/s, this mistake gives 1 kg m/s |  |
| LOM-04.3 | For a turn through theta uses the wrong half-angle function. | procedure | value | executable; checked on a hand-worked case and over random valid situations | turn through theta at constant speed; |dp|: correct 4 kg m/s, this mistake gives 6.93 kg m/s |  |

**Levels.** L1: head-on rebound, same speed; L2: head-on, different speeds; L3: oblique impact or turn through an angle; L4: combined with contact time (see LOM-05) or half a revolution of circular motion

**Exam relevance.** CBSE: medium; NEET: high; JEE Main: high; JEE Advanced: low

## LOM-05 Momentum and the second law

**Skill.** Relate impulse, change of momentum, contact time and average force; explain why a longer stopping time lowers the force.

**Intent.** Check that the student links average force to the CHANGE of momentum and the contact time, including a rebound.

**Must withhold (tested knowledge).** Impulse J = F_avg Delta t = Delta p (a vector). For the same change of momentum, a longer contact time gives a smaller average force (catching with the hands drawn back, air bags, sand pits). The impulse depends on the change of velocity, including a reversal, not on the final velocity alone.

**May state.** contact time; mass; velocities with their directions; 'brought to rest' or 'rebounds'

**Physical validity conditions.**
- contact time realistic (milliseconds to tenths of a second)
- rebound speed not greater than the incoming speed

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-05.0 | Uses the final or initial momentum instead of the change (ignores a rebound). | procedure | value | executable; checked on a hand-worked case and over random valid situations | ball rebounds u -> v in time dt; average force: correct 300 N, this mistake gives 200 N |  |
| LOM-05.1 | Multiplies by the time instead of dividing. | procedure | value | executable; checked on a hand-worked case and over random valid situations | ball rebounds u -> v in time dt; average force: correct 300 N, this mistake gives 0.12 N s^2 |  |
| LOM-05.2 | Drawing the hands back reduces the impulse. | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-05.3 | Treats impulse as a force. | slip | value | executable; checked on a hand-worked case and over random valid situations | ball rebounds u -> v in time dt; average force: correct 300 N, this mistake gives 6 N (the impulse value in kg m/s, labelled N) |  |

**Levels.** L1: J = F Dt; L2: average force to stop a body; L3: rebound, with directions; L4: speeds from a drop height and a rebound height (kinematics) before the force

**Exam relevance.** CBSE: high; NEET: high; JEE Main: medium; JEE Advanced: low

## LOM-06 Momentum and the second law

**Skill.** Obtain the impulse, and hence a change or final value of velocity, from the area under a force-time graph, including portions below the axis.

**Intent.** Check that the student reads impulse as the signed AREA under a net-force-time graph and adds it to the initial momentum.

**Must withhold (tested knowledge).** For a graph of the NET force on a body moving along a line: the impulse equals the signed area under the F-t graph; the change in velocity is that area divided by the mass; areas below the time axis subtract; the final velocity is the initial velocity plus the area over m.

**May state.** the graph with labelled axes and values; initial velocity; mass

**Physical validity conditions.**
- the graph is of the NET force on the body
- the graph is made of straight segments with values readable at grid points
- the initial velocity is not zero when the 'ignores the initial velocity' error is used

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-06.0 | Takes the impulse as peak force times total time. | procedure | value | executable; checked on a hand-worked case and over random valid situations | net-force-time graph (triangle then negative step); final velocity: correct 7 m/s, this mistake gives 31 m/s |  |
| LOM-06.1 | Adds the magnitudes of positive and negative areas. | belief | value | executable; checked on a hand-worked case and over random valid situations | net-force-time graph (triangle then negative step); final velocity: correct 7 m/s, this mistake gives 15 m/s |  |
| LOM-06.2 | Forgets the 1/2 for triangular parts. | slip | value | executable; checked on a hand-worked case and over random valid situations | net-force-time graph (triangle then negative step); final velocity: correct 7 m/s, this mistake gives 17 m/s |  |
| LOM-06.3 | Ignores the initial velocity. | procedure | value | executable; checked on a hand-worked case and over random valid situations | net-force-time graph (triangle then negative step); final velocity: correct 7 m/s, this mistake gives 6 m/s |  |

**Levels.** L2: one triangle or rectangle; L3: trapezium or two pieces; L4: a negative portion with non-zero initial velocity; time at which speed is greatest

**Exam relevance.** CBSE: low; NEET: medium; JEE Main: medium; JEE Advanced: low

## LOM-07 Momentum and the second law

**Skill.** Find the force from the rate of change of momentum, F = dp/dt, given p(t) as a formula or a p-t graph.

**Intent.** Check that the student finds force as the RATE of change of momentum (derivative or slope), not momentum divided by time.

**Must withhold (tested knowledge).** The net force is the instantaneous rate of change of momentum, dp/dt: the derivative of p(t) or the slope of the p-t graph, not p/t. A straight p-t line means a constant force; a horizontal p-t line means zero net force.

**May state.** p(t) with units; the p-t graph; the instant asked

**Physical validity conditions.**
- p(t) includes a constant term (otherwise 'p/t' and 'dropped power factor' give the same value)
- the instant asked is not t = 0

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-07.0 | Divides momentum by time instead of differentiating. | procedure | value | executable; checked on a hand-worked case and over random valid situations | p(t) = p0 + b t^n; force at t0: correct 12 N, this mistake gives 8 N |  |
| LOM-07.1 | Drops the power factor when differentiating. | slip | value | executable; checked on a hand-worked case and over random valid situations | p(t) = p0 + b t^n; force at t0: correct 12 N, this mistake gives 6 N |  |
| LOM-07.2 | Reads the force as the value of p on the graph, not its slope. | belief | value | executable; checked on a hand-worked case and over random valid situations | p(t) = p0 + b t^n; force at t0: correct 12 N, this mistake gives 16 N |  |
| LOM-07.3 | A flat p-t segment still has a force (motion needs force). | belief | statement | needs the statement bank (K7, not built) |  |  |

**Levels.** L2: p linear in t; L3: polynomial p(t) at an instant; L4: p-t graph with several segments; vector p(t) in i, j and |F|

**Exam relevance.** CBSE: low; NEET: medium; JEE Main: medium; JEE Advanced: low

## LOM-08 Momentum and the second law

**Skill.** Compute the force exerted or needed when mass is gained or ejected at a steady rate: bullets fired per second, a water jet stopped by a wall, sand falling on a moving conveyor belt, rocket thrust.

**Intent.** Check that the student finds force as the rate of momentum transfer when mass flows (bullets, jets, belts, rockets).

**Must withhold (tested knowledge).** Force = rate of momentum transfer = (dm/dt) x (relative velocity): n bullets of mass m per second at speed v need F = n m v; a jet of density rho, area A and speed v that is stopped (not rebounded) exerts rho A v^2; to keep a belt at constant speed v while sand lands on it at dm/dt the extra force is v dm/dt; rocket thrust = v_rel dm/dt.

**May state.** rates in kg/s or per minute; speeds; jet area and density; 'the water does not rebound'

**Physical validity conditions.**
- rates are realistic (for example at most about 1000 bullets per minute)
- a jet is stopped, not rebounded, unless the rebound is stated

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-08.0 | Uses the momentum of one bullet as the force. | procedure | value | executable; checked on a hand-worked case and over random valid situations | N bullets per minute of mass m at v; average force: correct 10 N, this mistake gives 5 N |  |
| LOM-08.1 | Does not convert 'per minute' to 'per second'. | slip | value | executable; checked on a hand-worked case and over random valid situations | N bullets per minute of mass m at v; average force: correct 10 N, this mistake gives 600 N |  |
| LOM-08.2 | Water jet: forgets that the mass rate already contains v. | procedure | value | executable; checked on a hand-worked case and over random valid situations | water jet (rho, A, v) stopped by a wall; force: correct 200 N, this mistake gives 20 N |  |
| LOM-08.3 | Constant belt speed needs no force, or half of v dm/dt (energy reasoning). | belief | value | executable; checked on a hand-worked case and over random valid situations | sand falls at dm/dt on a belt kept at speed v; extra force: correct 10 N, this mistake gives 5 N |  |

**Levels.** L2: bullets per second; L3: water jet or conveyor belt; L4: rocket initial acceleration (thrust - weight)/m; L5: jet rebounding at an angle

**Exam relevance.** CBSE: low; NEET: low-medium (bullets); JEE Main: medium; JEE Advanced: medium

## LOM-09 Third law

**Skill.** Identify third-law (action-reaction) force pairs and distinguish them from pairs of forces that balance on one body.

**Intent.** Check that the student identifies action-reaction pairs (different bodies, same type of force) and does not confuse them with balanced forces on one body.

**Must withhold (tested knowledge).** Action and reaction act on different bodies, are equal in magnitude and opposite in direction, act along the same line and at the same time, and are of the same physical type: the reaction to a normal force is a normal force, to friction is friction, to a string's pull on a body is that body's pull on the string, to gravity is gravity. Because they act on different bodies they never cancel for either body; they cancel only when both bodies are treated together as one system (internal forces). The reaction to a body's weight is the body's gravitational pull on the Earth, not the normal force on the body.

**May state.** the bodies involved; 'light string' when forces along it are discussed

**Physical validity conditions.**
- forces are contact or gravitational (the syllabus cases)
- the bodies involved are named

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-09.0 | The weight of a book and the table's normal force on it are an action-reaction pair. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |
| LOM-09.1 | In a collision the heavier, faster or 'active' body exerts the larger force. | belief | value | executable; checked on a hand-worked case and over random valid situations | truck (m1) hits car (m2); ratio of the forces they exert on each other: correct 1 1, this mistake gives 20 1 |  |
| LOM-09.2 | Action and reaction cancel, so a horse cannot pull a cart. | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-09.3 | The reaction comes after the action. | belief | statement | needs the statement bank (K7, not built) |  |  |

**Levels.** L1: name the pair in a two-body situation; L2: three bodies (book, table, Earth); L3: which forces decide the motion of a multi-body system (horse, cart, ground); L4: equal forces but unequal accelerations in a collision

**Exam relevance.** CBSE: high; NEET: high; JEE Main: medium; JEE Advanced: low

## LOM-10 Third law

**Skill.** Find the common acceleration of blocks in contact pushed by a force and the contact force between two of them.

**Intent.** Check that the student finds the contact force as the force needed to accelerate (and drag) the blocks AHEAD of the interface.

**Must withhold (tested knowledge).** While the blocks slide: the common acceleration is (net external force)/(total mass); the contact force at an interface equals the force needed to accelerate everything ahead of it, m_ahead x a (plus the kinetic friction on those blocks when the surface is rough); so it depends on which side is pushed, and with the same mu_k for all blocks it is independent of mu_k. If the push does not exceed the total limiting friction the blocks stay at rest and the contact force depends on how static friction is shared, which is not asked.

**May state.** masses and their order; the applied force and the block it acts on; smooth, or one common mu; g

**Physical validity conditions.**
- the blocks slide (the push exceeds the total limiting friction)
- one common coefficient of friction, or smooth

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-10.0 | The whole applied force is passed on. | belief | value | executable; checked on a hand-worked case and over random valid situations | blocks m1 (pushed), m2, m3 sliding, common mu_k; contact force m1-m2: correct 48 N, this mistake gives 60 N |  |
| LOM-10.1 | Uses the mass of the block that is pushed directly. | procedure | value | executable; checked on a hand-worked case and over random valid situations | blocks m1 (pushed), m2, m3 sliding, common mu_k; contact force m1-m2: correct 48 N, this mistake gives 8 N |  |
| LOM-10.2 | Forgets the friction on the block ahead (rough surface). | procedure | value | executable; checked on a hand-worked case and over random valid situations | blocks m1 (pushed), m2, m3 sliding, common mu_k; contact force m1-m2: correct 48 N, this mistake gives 32 N |  |
| LOM-10.3 | The contact force is the same whichever side is pushed. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |

**Levels.** L2: two blocks, smooth; L3: three blocks, a named interface; L4: rough surface with common mu; push from the other side compared

**Exam relevance.** CBSE: medium; NEET: high; JEE Main: high; JEE Advanced: low

## LOM-11 Conservation of momentum

**Skill.** Apply conservation of linear momentum when an isolated system splits: gun recoil, an explosion into two or three fragments.

**Intent.** Check that the student conserves total momentum (a vector) in recoil and explosions.

**Must withhold (tested knowledge).** With zero net external force the total momentum (a vector) is unchanged; for a system initially at rest the fragments' momenta add to zero, so the recoil momentum equals the bullet's momentum (velocities are inversely proportional to masses), and a third fragment's momentum is equal and opposite to the vector sum of the other two.

**May state.** masses; velocities and their directions; 'initially at rest'; neglect external forces during the short event

**Physical validity conditions.**
- external forces negligible during the short event
- for three fragments, two directions are given so the third is determined

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-11.0 | Equal velocities instead of equal momenta. | belief | value | executable; checked on a hand-worked case and over random valid situations | gun M fires bullet m at v; recoil speed: correct 2 m/s, this mistake gives 400 m/s |  |
| LOM-11.1 | Adds the momentum magnitudes of perpendicular fragments. | belief | value | executable; checked on a hand-worked case and over random valid situations | body at rest explodes; two fragments at right angles with p1, p2; third fragment's momentum: correct 5 kg m/s, this mistake gives 7 kg m/s |  |
| LOM-11.2 | Includes the bullet's mass in the recoiling mass. | procedure | value | not usable as a distractor (see note) | gun M fires bullet m at v; recoil speed: correct 2 m/s, this mistake gives 1.99 m/s | with real gun and bullet masses (m << M) mv/(M+m) is within 1% of mv/M: not usable as a distractor |
| LOM-11.3 | Ignores the initial momentum of a moving body that explodes. | procedure | value | executable; checked on a hand-worked case and over random valid situations | body M0 moving at u explodes into two; m1 goes on at v1; velocity of the other: correct -3 m/s, this mistake gives -6 m/s |  |

**Levels.** L1: gun recoil; L2: two fragments from rest; L3: three fragments, two of them perpendicular; L4: explosion of a moving body, or at the top of a projectile's path; L5: with kinetic-energy shares (cross-chapter)

**Exam relevance.** CBSE: high; NEET: high; JEE Main: high; JEE Advanced: medium

## LOM-12 Conservation of momentum

**Skill.** Use momentum conservation along a chosen direction when masses join or separate during motion: a load dropped vertically onto a moving cart, a person jumping off or running on a trolley or boat, an object sticking to another.

**Intent.** Check that the student conserves momentum only along a force-free direction and uses ground-frame velocities.

**Must withhold (tested knowledge).** Only the momentum component along which the external force is zero is conserved; a load dropped vertically onto a moving cart adds mass but no horizontal momentum, so the cart slows; every velocity in the momentum equation must be relative to the ground, so a velocity given relative to a trolley is converted using the trolley's velocity after the event.

**May state.** masses; velocities; 'frictionless track'; whether a velocity is relative to the ground or to the trolley (stated as data; the conversion is tested)

**Physical validity conditions.**
- no horizontal external force (smooth track)
- a velocity relative to the trolley is stated as relative to the trolley AFTER the event

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-12.0 | The cart's speed is unchanged when a load is dropped onto it. | belief | value | executable; checked on a hand-worked case and over random valid situations | load m dropped vertically onto cart M moving at u; new speed: correct 2.4 m/s, this mistake gives 3 m/s |  |
| LOM-12.1 | Uses a velocity relative to the trolley as if it were relative to the ground. | procedure | value | executable; checked on a hand-worked case and over random valid situations | person m on trolley M, both at u; jumps with v_rel relative to the trolley (after); trolley velocity: correct 4.78 m/s, this mistake gives 10.8 m/s |  |
| LOM-12.2 | Converts the relative velocity with the trolley's initial velocity. | procedure | value | executable; checked on a hand-worked case and over random valid situations | person m on trolley M, both at u; jumps with v_rel relative to the trolley (after); trolley velocity: correct 4.78 m/s, this mistake gives 8.25 m/s |  |
| LOM-12.3 | Ignores the person's (or load's) share of the initial momentum. | procedure | value | executable; checked on a hand-worked case and over random valid situations | person m on trolley M, both at u; jumps with v_rel relative to the trolley (after); trolley velocity: correct 4.78 m/s, this mistake gives 3.67 m/s |  |

**Levels.** L2: load dropped onto a moving cart; L3: person jumps off with a ground speed; L4: person jumps with a speed relative to the trolley; L5: several people jump one at a time vs together (compare)

**Exam relevance.** CBSE: low; NEET: medium; JEE Main: high; JEE Advanced: high

## LOM-13 Conservation of momentum

**Skill.** Decide which forces are internal and which external for a chosen system, and use this to find the system's acceleration or to decide whether, and along which direction, momentum is conserved.

**Intent.** Check that the student separates internal from external forces for a chosen system.

**Must withhold (tested knowledge).** Internal forces come in third-law pairs inside the system and cannot change its total momentum or the acceleration of its centre of mass; the acceleration of bodies moving together is (sum of external forces)/(total mass); momentum is conserved along a direction only if the net external force along it is zero.

**May state.** the set of bodies; frictionless surfaces; which forces act

**Physical validity conditions.**
- the system boundary is stated
- frictionless surfaces where momentum conservation is asked

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-13.0 | A person in a boat can drive it forward by pushing on its mast. | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-13.1 | Internal tensions are added to the system's net force. | procedure | value | executable; checked on a hand-worked case and over random valid situations | m1 (pulled) and m2 joined by a string, smooth; acceleration: correct 4 m/s^2, this mistake gives 6.4 m/s^2 |  |
| LOM-13.2 | Momentum is conserved for a ball bouncing on the floor (or falling). | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-13.3 | No component of momentum is conserved if any external force acts. | belief | statement | needs the statement bank (K7, not built) |  |  |

**Levels.** L1: classify forces as internal or external; L2: system acceleration from external forces; L3: the conserved component in a two-dimensional event

**Exam relevance.** CBSE: medium; NEET: medium; JEE Main: medium; JEE Advanced: medium

## LOM-14 Equilibrium and free-body diagrams

**Skill.** Draw, or choose, the correct free-body diagram of a chosen body: every force acting on it, none that it exerts, each in the right direction.

**Intent.** Check that the student draws only real forces, each exerted ON the body BY an identified agent, in the right direction.

**Must withhold (tested knowledge).** The forces on a body in this chapter's situations are: its weight (down); a normal force from each surface it presses on (perpendicular to that surface, pushing, zero if the body is about to leave it); friction along each rough contact (opposing relative motion or its tendency); a tension along each attached string (pulling away from the body); spring forces; buoyancy or drag only when stated; and stated applied forces. Each force has an agent. There is no 'force of motion', and in an inertial frame no separate centripetal or centrifugal force.

**May state.** the situation; which surfaces are rough; which body to isolate; 'light string'

**Physical validity conditions.**
- every force has an agent (another body, a surface, a string, a spring or the Earth)
- a normal force only where the body presses on a surface, pushing, perpendicular to it, and not negative
- friction only at a rough contact, parallel to the surface, at most mu_s N while static
- tension only along an attached string, pulling away from the body
- the net force agrees with the stated motion (zero at rest or at constant velocity)
- no centripetal, centrifugal or 'force of motion' arrow in a ground-frame diagram

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-14.0 | A 'force of motion' acts along the velocity. | belief | diagram | needs the free-body-diagram capability (K8, not built) |  |  |
| LOM-14.1 | The normal force on an incline is vertical. | belief | diagram | needs the free-body-diagram capability (K8, not built) |  |  |
| LOM-14.2 | Forces the body exerts on others belong on its diagram. | belief | diagram | needs the free-body-diagram capability (K8, not built) |  |  |
| LOM-14.3 | Centripetal force is an extra force to draw. | belief | diagram | needs the free-body-diagram capability (K8, not built) |  |  |
| LOM-14.4 | Friction always points against the velocity, even when static friction drives the body. | belief | diagram | needs the free-body-diagram capability (K8, not built) |  |  |
| LOM-14.5 | Passive forces are left out. | procedure | diagram | needs the free-body-diagram capability (K8, not built) |  |  |

**Levels.** L1: one block on level ground; L2: incline, hanging body or string at an angle; L3: one body of a multi-body system (stacked blocks, pulley); L4: accelerating frame or circular motion with subtle static-friction direction

**Exam relevance.** CBSE: high (drawn in board answers); NEET: medium; JEE Main: medium (implicit in every dynamics item); JEE Advanced: medium (implicit)

## LOM-15 Equilibrium and free-body diagrams

**Skill.** Find unknown tensions or forces on a particle in equilibrium under three or more concurrent forces, e.g. a weight held by two strings at given angles, or a hanging weight pulled aside by a horizontal force.

**Intent.** Check that the student resolves forces on a particle at rest (components, Lami or a closed triangle) instead of sharing the weight.

**Must withhold (tested knowledge).** Equilibrium means the vector sum is zero: Sum Fx = 0 and Sum Fy = 0 (equivalently Lami's theorem, each force proportional to the sine of the angle between the other two, or a closed force triangle). String tensions depend on the angles and are not simple shares of the weight; with symmetric strings at angle alpha to the vertical, T = W/(2 cos alpha).

**May state.** the angles AND the line each is measured from; the weight or mass; g; 'light inextensible strings', 'the knot is at rest'

**Physical validity conditions.**
- the knot or particle is at rest
- strings light
- angles between 10 and 75 degrees from the vertical, and not 45 when the sine-cosine swap is used
- unequal angles when Lami's adjacent-angle error is used

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-15.0 | Each of two strings carries half the weight. | belief | value | executable; checked on a hand-worked case and over random valid situations | weight W on two symmetric strings at alpha to the vertical; tension: correct 100 N, this mistake gives 50 N | close to the correct answer in 12% of valid situations (weight W on two symmetric strings at alpha to the vertical; tension); the generator must avoid those situations |
| LOM-15.1 | Swaps sine and cosine (angle from horizontal read as from vertical). | procedure | value | executable; checked on a hand-worked case and over random valid situations | weight W on two symmetric strings at alpha to the vertical; tension: correct 100 N, this mistake gives 57.7 N |  |
| LOM-15.2 | Uses the adjacent angle in Lami's theorem. | procedure | value | executable; checked on a hand-worked case and over random valid situations | weight W on strings at a1, a2 to the vertical; tension in string 1: correct 86.6 N, this mistake gives 50 N |  |
| LOM-15.3 | Resolves the weight instead of the tensions. | procedure | value | executable; checked on a hand-worked case and over random valid situations | weight W on two symmetric strings at alpha to the vertical; tension: correct 100 N, this mistake gives 25 N |  |

**Levels.** L2: two symmetric strings; L3: asymmetric angles (two unknowns); L4: horizontal pull deflecting a hanging weight; largest weight before a string breaks; L5: two knots in a chain

**Exam relevance.** CBSE: high; NEET: high; JEE Main: medium; JEE Advanced: low

## LOM-16 Equilibrium and free-body diagrams

**Skill.** Find the net force of several concurrent forces, the single force needed for equilibrium, or the net force left when one force of a balanced set is removed.

**Intent.** Check that the student finds a resultant or equilibrant as a vector sum and knows that removing one force of a balanced set leaves its reverse.

**Must withhold (tested knowledge).** The equilibrant is equal and opposite to the resultant; if forces are in equilibrium and one is removed, the resultant of the rest equals that force reversed; equal forces spread symmetrically (e.g. three at 120 degrees) sum to zero.

**May state.** magnitudes and directions; 'the particle was in equilibrium'

**Physical validity conditions.**
- the original set is in equilibrium

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-16.0 | The rest stay balanced after one force is removed. | belief | value | executable; checked on a hand-worked case and over random valid situations | F1, F2 at right angles and F3 balancing them; F1 removed; resultant: correct 6 N, this mistake gives 0 N |  |
| LOM-16.1 | Adds the magnitudes of non-parallel forces. | procedure | value | executable; checked on a hand-worked case and over random valid situations | F1, F2 at right angles and F3 balancing them; F1 removed; resultant: correct 6 N, this mistake gives 18 N |  |
| LOM-16.2 | The equilibrant points along the resultant. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |

**Levels.** L1: two perpendicular forces; L2: three forces by components; L3: remove one force from a balanced set; L4: the particle's acceleration after the removal

**Exam relevance.** CBSE: medium; NEET: high; JEE Main: medium; JEE Advanced: low

## LOM-17 Friction

**Skill.** Decide whether a body at rest starts to move under an applied force, and find the friction force in either case.

**Intent.** Check that the student treats static friction as ADJUSTABLE up to its limit, and decides whether the body moves before computing.

**Must withhold (tested knowledge).** For a horizontal applied force on a level surface: static friction adjusts to the applied force up to its limit mu_s N; if the applied force does not exceed mu_s N the body stays at rest and the friction equals the applied force (not mu_s N); once sliding, kinetic friction mu_k N acts, usually smaller than mu_s N, and a = (F - mu_k N)/m. (For a force at an angle the normal force changes: LOM-18.)

**May state.** mu_s and mu_k; mass; g; the applied force; 'initially at rest'

**Physical validity conditions.**
- the applied force is horizontal on a level surface
- mu_k is less than mu_s

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-17.0 | Friction on a resting body always equals mu_s N. | belief | value | executable; checked on a hand-worked case and over random valid situations | F below mu_k mg: friction on the resting block: correct 12 N, this mistake gives 20 N |  |
| LOM-17.1 | Uses mu_k as the threshold for starting. | procedure | value | executable; checked on a hand-worked case and over random valid situations | mu_k mg < F < mu_s mg, block initially at rest: acceleration: correct 0 m/s^2, this mistake gives 0.4 m/s^2 |  |
| LOM-17.2 | Keeps using mu_s after sliding starts. | procedure | value | executable; checked on a hand-worked case and over random valid situations | F above mu_s mg: acceleration once sliding: correct 3 N, this mistake gives 2 N | close to the correct answer in 12% of valid situations (F above mu_s mg: acceleration once sliding); the generator must avoid those situations |
| LOM-17.3 | A body at rest feels no friction. | belief | value | executable; checked on a hand-worked case and over random valid situations | F below mu_k mg: friction on the resting block: correct 12 N, this mistake gives 0 N |  |

**Levels.** L1: limiting friction; L2: below the limit: the body stays, f = F; L3: above the limit: acceleration with mu_k; L4: force growing with time: when motion starts and the later acceleration; f vs F graph

**Exam relevance.** CBSE: high; NEET: high; JEE Main: high; JEE Advanced: medium

## LOM-18 Friction

**Skill.** Find the normal force, and hence the limiting friction, when it is not simply mg: a pull or push at an angle, an extra vertical force, an incline, a body pressed against a wall.

**Intent.** Check that the student finds the normal force from the perpendicular balance instead of assuming N = mg.

**Must withhold (tested knowledge).** The normal force is whatever the perpendicular balance requires. Pulled at theta above the horizontal, N = mg - F sin(theta) (while F sin(theta) < mg); pushed at theta below the horizontal, N = mg + F sin(theta). For the same angle and mu_s, the force needed to START sliding is smaller when pulling, mu_s mg/(cos theta + mu_s sin theta), than when pushing, mu_s mg/(cos theta - mu_s sin theta), and a push cannot start the body at all if tan(theta) >= 1/mu_s. On a fixed incline with no other perpendicular force, N = mg cos(theta). A block pressed against a vertical wall by a horizontal F has N = F; it is held if mu_s F >= mg, and then the static friction equals mg, not mu_s F.

**May state.** angle and direction of each applied force; mu; mass; g

**Physical validity conditions.**
- for a pull at an angle, F sin(theta) < mg (otherwise the body lifts off)
- for a push at an angle, tan(theta) < 1/mu_s if motion is to be possible
- for a block held on a wall, mu_s F >= mg
- on an incline, no other force with a perpendicular component and the incline fixed

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-18.0 | The normal force is always mg. | belief | value | executable; checked on a hand-worked case and over random valid situations | pull F at theta above the horizontal; normal force: correct 70 N, this mistake gives 100 N |  |
| LOM-18.1 | Gets the sign of the vertical component wrong (pull vs push). | procedure | value | executable; checked on a hand-worked case and over random valid situations | pull F at theta above the horizontal; normal force: correct 70 N, this mistake gives 130 N |  |
| LOM-18.2 | Uses the horizontal component in the vertical balance. | procedure | value | executable; checked on a hand-worked case and over random valid situations | pull F at theta above the horizontal; normal force: correct 70 N, this mistake gives 60 N | close to the correct answer in 20% of valid situations (pull F at theta above the horizontal; normal force); the generator must avoid those situations |
| LOM-18.3 | On a wall, friction is mu m g or N = mg. | belief | value | executable; checked on a hand-worked case and over random valid situations | block held against a wall by horizontal F; friction on it: correct 20 N, this mistake gives 10 N |  |
| LOM-18.4 | Static friction on the held block equals mu_s F (its maximum). | belief | value | executable; checked on a hand-worked case and over random valid situations | block held against a wall by horizontal F; friction on it: correct 20 N, this mistake gives 25 N |  |

**Levels.** L2: incline normal force; L3: pull vs push compared; L4: least horizontal force to hold a block against a wall; force at an angle to start motion (LOM-19)

**Exam relevance.** CBSE: medium; NEET: high; JEE Main: high; JEE Advanced: low

## LOM-19 Friction

**Skill.** Find the least force that starts a body moving on a rough horizontal surface when the force may act at any angle, and the angle at which it is least.

**Intent.** Check that the student sees that a pull angled upward lowers the normal force, and finds the best angle (tan theta = mu).

**Must withhold (tested knowledge).** Pulling at theta above the horizontal, the force needed is F(theta) = mu m g/(cos theta + mu sin theta); it is least when tan theta = mu, and then F_min = mu m g/sqrt(1 + mu^2).

**May state.** mu; m; g; 'the pull may be applied at any angle'

**Physical validity conditions.**
- mu_s between 0.3 and 1.0 and not near 1 (then 45 degrees is almost the best angle)
- prefer asking for the ANGLE; when asking for the least force use mu_s of at least 0.5 (for small mu the wrong forces are within 5% of the key)

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-19.0 | The least force is horizontal. | belief | value | executable; checked on a hand-worked case and over random valid situations | least force to start a block (any angle); its size: correct 37.1 N, this mistake gives 40 N || least force to start a block (any angle); its angle above the horizontal (degrees): correct 21.8 deg, this mistake gives 0 deg | close to the correct answer in 25% of valid situations (least force to start a block (any angle); its size); the generator must avoid those situations |
| LOM-19.1 | The best angle is 45 degrees, or tan theta = 1/mu. | belief | value | executable; checked on a hand-worked case and over random valid situations | least force to start a block (any angle); its size: correct 37.1 N, this mistake gives 40.4 N || least force to start a block (any angle); its size: correct 37.1 N, this mistake gives 53.9 N || least force to start a block (any angle); its angle above the horizontal (degrees): correct 21.8 deg, this mistake gives 45 deg || least force to start a block (any angle); its angle above the horizontal (degrees): correct 21.8 deg, this mistake gives 68.2 deg | close to the correct answer in 55% of valid situations (least force to start a block (any angle); its size); the generator must avoid those situations close to the correct answer in 30% of valid situations (least force to start a block (any angle); its size); the generator must avoid those situations |
| LOM-19.2 | Forgets the square root. | slip | value | executable; checked on a hand-worked case and over random valid situations | least force to start a block (any angle); its size: correct 37.1 N, this mistake gives 34.5 N | close to the correct answer in 25% of valid situations (least force to start a block (any angle); its size); the generator must avoid those situations |

**Levels.** L3: force at a given angle; L4: least force and its angle; L5: least force to push a body up an incline at an angle

**Exam relevance.** CBSE: none; NEET: low; JEE Main: medium; JEE Advanced: medium

## LOM-20 Friction

**Skill.** Find the deceleration, stopping distance or stopping time of a body sliding on a rough horizontal surface, and compare bodies of different mass or speed.

**Intent.** Check that the student finds the deceleration mu_k g (independent of mass) and the stopping distance.

**Must withhold (tested knowledge).** On a level surface kinetic friction gives a deceleration mu_k g, independent of the mass; the stopping distance is u^2/(2 mu_k g) and the stopping time u/(mu_k g).

**May state.** initial speed; mu_k; g

**Physical validity conditions.**
- level surface
- mu_k less than mu_s when both are given

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-20.0 | The deceleration equals mu. | slip | value | executable; checked on a hand-worked case and over random valid situations | sliding to rest from u; stopping distance: correct 20 m, this mistake gives 200 m |  |
| LOM-20.1 | A heavier body slides a shorter (or longer) distance. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |
| LOM-20.2 | Forgets the 2. | slip | value | executable; checked on a hand-worked case and over random valid situations | sliding to rest from u; stopping distance: correct 20 m, this mistake gives 40 m |  |
| LOM-20.3 | Uses mu_s when both are given. | procedure | value | executable; checked on a hand-worked case and over random valid situations | sliding to rest from u; stopping distance: correct 20 m, this mistake gives 12.5 m |  |

**Levels.** L2: deceleration; L3: stopping distance or time; L4: ratio across masses or speeds; mu from a measured distance; L5: friction varying with position, or with an incline

**Exam relevance.** CBSE: high; NEET: high; JEE Main: medium; JEE Advanced: low

## LOM-21 Friction

**Skill.** For a body on a rough incline, decide whether it slides, find the friction when it does not, and find the acceleration when it slides down, is projected up, or is pushed or held by a force along the incline.

**Intent.** Check that the student decides first whether the block slides, and gives friction the direction that opposes the relative motion on an incline.

**Must withhold (tested knowledge).** A body at rest stays if tan(theta) <= mu_s (angle of repose: tan(theta_r) = mu_s), and then the static friction is mg sin(theta), not mu_s mg cos(theta); sliding down, a = g(sin(theta) - mu_k cos(theta)); moving up, the deceleration is g(sin(theta) + mu_k cos(theta)), because friction opposes the relative motion; a force along the incline moves the body up at constant speed if F = mg(sin(theta) + mu_k cos(theta)), and just prevents it sliding down if F = mg(sin(theta) - mu_s cos(theta)) (only needed when tan(theta) > mu_s).

**May state.** theta; mu_s, mu_k; m; g; initial velocity and its direction

**Physical validity conditions.**
- for 'slides down', tan(theta) > mu_s; for 'stays at rest', tan(theta) <= mu_s
- for a body projected up, tan(theta) > mu_k if the 'friction up the slope' error is used

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-21.0 | Friction always acts up the slope. | belief | value | executable; checked on a hand-worked case and over random valid situations | projected up a rough incline at u; distance travelled up: correct 4 m, this mistake gives 8 m |  |
| LOM-21.1 | Uses mu m g instead of mu m g cos(theta). | procedure | value | executable; checked on a hand-worked case and over random valid situations | projected up a rough incline at u; distance travelled up: correct 4 m, this mistake gives 3.76 m | close to the correct answer in 34% of valid situations (projected up a rough incline at u; distance travelled up); the generator must avoid those situations |
| LOM-21.2 | Swaps sine and cosine. | procedure | value | executable; checked on a hand-worked case and over random valid situations | projected up a rough incline at u; distance travelled up: correct 4 m, this mistake gives 3.37 m | close to the correct answer in 14% of valid situations (projected up a rough incline at u; distance travelled up); the generator must avoid those situations |
| LOM-21.3 | Static friction on a resting block is mu_s m g cos(theta). | belief | value | executable; checked on a hand-worked case and over random valid situations | block at rest on an incline (tan theta < mu_s); friction: correct 10 N, this mistake gives 12.1 N |  |
| LOM-21.4 | Any block on any incline slides. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |

**Levels.** L2: smooth incline; L3: rough incline, sliding down; L4: projected up and returning (time-up to time-down ratio); range of holding forces; L5: coupled to connected bodies (LOM-26)

**Exam relevance.** CBSE: high; NEET: high; JEE Main: high; JEE Advanced: medium

## LOM-22 Friction

**Skill.** Determine the direction of static friction from the tendency of relative motion, including cases where friction drives the motion: a box on an accelerating truck, walking, a car's driving wheels.

**Intent.** Check that the student gives static friction the direction that opposes the TENDENCY of relative motion, including when friction drives the motion.

**Must withhold (tested knowledge).** Friction opposes the relative motion (or its tendency) of the two surfaces, not the motion relative to the ground: on an accelerating truck static friction on the box points forward and can give it at most mu_s g; when a person pushes off while walking, or a car accelerates with its driven wheels rolling without slipping, the ground's static friction on the foot or driving wheel points forward; when braking it points backward.

**May state.** mu_s; the truck's acceleration; 'the box does not slip'

**Physical validity conditions.**
- the box does not slip unless slipping is asked
- mu_k less than mu_s

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-22.0 | Friction always opposes the body's velocity. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |
| LOM-22.1 | The largest acceleration without slipping is g/mu_s or mu_s. | procedure | value | executable; checked on a hand-worked case and over random valid situations | box on a truck bed; largest truck acceleration without slipping: correct 4 m/s^2, this mistake gives 25 m/s^2 || box on a truck bed; largest truck acceleration without slipping: correct 4 m/s^2, this mistake gives 0.4 m/s^2 |  |
| LOM-22.2 | Uses mu_k for the no-slip limit. | procedure | value | executable; checked on a hand-worked case and over random valid situations | box on a truck bed; largest truck acceleration without slipping: correct 4 m/s^2, this mistake gives 3 m/s^2 |  |
| LOM-22.3 | The box moves backward relative to the ground when it slips. | belief | statement | needs the statement bank (K7, not built) |  |  |

**Levels.** L1: friction direction when walking; L2: largest truck acceleration without slipping; L3: above the limit: the box's acceleration relative to the ground and to the truck; L4: time for the box to slide off the back

**Exam relevance.** CBSE: medium; NEET: high; JEE Main: medium; JEE Advanced: medium

## LOM-23 Friction

**Skill.** State and apply the laws of friction, and compare static, kinetic and rolling friction and ways of reducing friction.

**Intent.** Check that the student knows the empirical laws of friction precisely, especially kinetic vs LIMITING static friction.

**Must withhold (tested knowledge).** Limiting static friction mu_s N and kinetic friction mu_k N are proportional to the normal force and nearly independent of the apparent area of contact; kinetic friction is roughly independent of speed at ordinary speeds; usually mu_k < mu_s, so kinetic friction is less than LIMITING static friction (static friction itself can be anything from zero up to mu_s N, so 'static friction is larger than kinetic friction' is not true in general); mu depends on the pair of surfaces and can exceed 1; for the same load and surfaces rolling resistance is usually much smaller than sliding friction; lubricants, ball bearings and air cushions reduce friction; friction is needed for walking and braking.

**May state.** names of surfaces and situations

**Physical validity conditions.**
- statements compare kinetic friction with LIMITING (maximum) static friction, never with 'static friction' in general

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-23.0 | Friction is larger when the contact area is larger. | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-23.1 | Kinetic friction is greater than limiting static friction (it is harder to keep a body sliding than to start it). | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-23.2 | Friction is always harmful and should be removed. | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-23.3 | A coefficient of friction can never exceed 1. | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-23.4 | Static friction always has its largest value, mu_s N. | belief | statement | needs the statement bank (K7, not built) |  |  |

**Levels.** L1: recall a law; L2: choose the arrangement with least friction; L3: assertion-reason link

**Exam relevance.** CBSE: high; NEET: high; JEE Main: low; JEE Advanced: none

## LOM-24 Friction

**Skill.** For one block on another with friction between them (and possibly with the ground), and a force on one of them, decide whether they move together and find the accelerations.

**Intent.** Check that the student tests the 'move together' assumption against the friction limit between two stacked blocks.

**Must withhold (tested knowledge).** Assume a common acceleration and find the friction the top block needs; they move together only if that friction does not exceed mu_s N between them; otherwise both slide and kinetic friction mu_k m_top g acts forward on the slower block and backward on the faster. With a smooth floor, the largest force for common motion is mu_s (M + m) g when the lower block (mass M) is pulled, and mu_s m g (M + m)/M when the top block (mass m) is pulled.

**May state.** masses; mu between the blocks and with the ground; the applied force and the block it acts on; g

**Physical validity conditions.**
- the normal force between the blocks is m_top g (no vertical applied force)
- smooth floor unless a ground coefficient is given
- mu_k less than mu_s

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-24.0 | Friction between the blocks uses the total weight. | procedure | value | executable; checked on a hand-worked case and over random valid situations | force on the lower block; largest F for common motion: correct 24 N, this mistake gives 96 N |  |
| LOM-24.1 | They always move together. | belief | value | executable; checked on a hand-worked case and over random valid situations | lower block pulled above the limit; acceleration of the top block: correct 2 m/s^2, this mistake gives 5 m/s^2 |  |
| LOM-24.2 | Friction on the top block points backward when the lower block is pulled. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |
| LOM-24.3 | Largest force when pulling the top block is mu m g. | procedure | value | executable; checked on a hand-worked case and over random valid situations | force on the top block; largest F for common motion: correct 8 N, this mistake gives 6 N |  |

**Levels.** L3: together or not, and the common acceleration; L4: accelerations when they slip; L5: time for the top block to slide off; force growing with time; rough floor too

**Exam relevance.** CBSE: none; NEET: low; JEE Main: high; JEE Advanced: high

## LOM-25 Connected bodies

**Skill.** For blocks joined by light strings and pulled along a level surface (smooth, or with one common mu), find the acceleration and the tension in a chosen string.

**Intent.** Check that the student finds a string tension as the force needed for everything BEHIND the string.

**Must withhold (tested knowledge).** a = (F - total friction)/(total mass); the tension in a string equals the force needed to accelerate, and overcome the friction on, everything behind it: T = m_behind (a + mu g); a light string has the same tension all along.

**May state.** masses in order; F; mu; g; 'light inextensible strings'

**Physical validity conditions.**
- the blocks slide (the pull exceeds the total limiting friction)
- unequal masses when the 'equal shares' error is used
- the 'ignores friction' error only for acceleration items: with one common mu the tension does not depend on friction

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-25.0 | The tension equals F in every string. | belief | value | executable; checked on a hand-worked case and over random valid situations | tension in the string between m1 and m2: correct 25 N, this mistake gives 50 N |  |
| LOM-25.1 | Uses the mass in front of the string. | procedure | value | executable; checked on a hand-worked case and over random valid situations | tension in the string between m1 and m2: correct 25 N, this mistake gives 20 N |  |
| LOM-25.2 | Shares F equally between strings. | belief | value | executable; checked on a hand-worked case and over random valid situations | tension in the string between m1 and m2: correct 25 N, this mistake gives 33.3 N | close to the correct answer in 20% of valid situations (tension in the string between m1 and m2); the generator must avoid those situations |
| LOM-25.3 | Ignores friction in a (rough surface). | procedure | value | executable; checked on a hand-worked case and over random valid situations | tension in the string between m1 and m2: correct 25 N, this mistake gives 25 N || common acceleration of the train of blocks: correct 4 m/s^2, this mistake gives 5 m/s^2 | with one common mu the tension F m_behind/M does not depend on friction, so ignoring friction gives the key: use 25.3 only for acceleration items |

**Levels.** L2: two blocks, smooth; L3: three blocks, a named string; L4: rough surface; ratio of tensions; L5: largest F before a string of given strength breaks

**Exam relevance.** CBSE: high; NEET: high; JEE Main: high; JEE Advanced: low

## LOM-26 Connected bodies

**Skill.** For two bodies joined by a light string over a light frictionless fixed pulley (both hanging; one on a table; one on an incline), decide the direction of motion and find the acceleration, the tension and the force on the pulley's support.

**Intent.** Check that the student treats bodies on one string as one system with a common acceleration, and checks first whether friction holds them.

**Must withhold (tested knowledge).** Both bodies have the same magnitude of acceleration; a = (net driving force along the string)/(total mass): Atwood a = (m2 - m1) g/(m1 + m2), T = 2 m1 m2 g/(m1 + m2); table and hanging block, a = (m2 - mu_k m1) g/(m1 + m2) if m2 g > mu_s m1 g, otherwise at rest with T = m2 g; while the hanging body accelerates downward the tension is less than its weight; the force on the pulley is the vector sum of the two string tensions (2T for parallel strings, sqrt(2) T for perpendicular ones).

**May state.** masses; mu; angle; g; 'light string', 'light frictionless pulley'

**Physical validity conditions.**
- light string, light frictionless pulley
- for the 'held' case, m2 <= mu_s m1 on the table
- mu_k less than mu_s

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-26.0 | The tension equals the hanging body's weight. | belief | value | executable; checked on a hand-worked case and over random valid situations | Atwood; string tension: correct 24 N, this mistake gives 30 N |  |
| LOM-26.1 | Divides by only one mass. | procedure | value | executable; checked on a hand-worked case and over random valid situations | Atwood m1 < m2; acceleration: correct 2 m/s^2, this mistake gives 3.33 m/s^2 |  |
| LOM-26.2 | Adds the weights in the driving force. | procedure | value | executable; checked on a hand-worked case and over random valid situations | Atwood m1 < m2; acceleration: correct 2 m/s^2, this mistake gives 10 m/s^2 |  |
| LOM-26.3 | Assumes motion when friction (or the incline component) holds the system. | belief | value | executable; checked on a hand-worked case and over random valid situations | block m1 on a rough table, m2 hanging, held by static friction; acceleration: correct 0 m/s^2, this mistake gives 0.714 m/s^2 |  |
| LOM-26.4 | Force on the pulley equals T, or 2T for perpendicular strings. | procedure | value | executable; checked on a hand-worked case and over random valid situations | m1 on a smooth table, m2 hanging; force on the pulley: correct 11.3 N, this mistake gives 8 N || m1 on a smooth table, m2 hanging; force on the pulley: correct 11.3 N, this mistake gives 16 N |  |

**Levels.** L2: Atwood acceleration; L3: tension; table with friction (does it move?); L4: incline and hanging body with friction including the direction decision; force on the clamp; L5: pulley in an accelerating lift (LOM-32)

**Exam relevance.** CBSE: high; NEET: high; JEE Main: high; JEE Advanced: medium

## LOM-27 Connected bodies

**Skill.** Write and use the constraint between the accelerations of bodies joined by strings over movable pulleys (or along wedges), and the tension multiples it implies.

**Intent.** Check that the student writes the string-length constraint between accelerations instead of assuming they are equal.

**Must withhold (tested knowledge).** An inextensible string keeps its total length, so the displacements weighted by the number of strand segments add to zero: a block hanging from a movable pulley on two strands feels 2T and moves with half the acceleration of the free end; in general the bodies do not have equal accelerations, and the direction of motion must be found, not assumed.

**May state.** the arrangement (usually by figure); masses; g; 'light pulleys'

**Physical validity conditions.**
- light pulleys and strings
- 2m differs from M (otherwise the system stays at rest)
- the direction of motion is found, not stated

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-27.0 | All bodies have equal accelerations. | belief | value | executable; checked on a hand-worked case and over random valid situations | M on a movable pulley, m on the free end; acceleration of M (upward +): correct 1.25 m/s^2, this mistake gives 2 m/s^2 |  |
| LOM-27.1 | The block on the movable pulley feels T, not 2T. | procedure | value | executable; checked on a hand-worked case and over random valid situations | M on a movable pulley, m on the free end; acceleration of M (upward +): correct 1.25 m/s^2, this mistake gives -1 m/s^2 |  |
| LOM-27.2 | The free end moves half as far as the pulley (inverted constraint). | procedure | value | executable; checked on a hand-worked case and over random valid situations | M on a movable pulley, m on the free end; acceleration of M (upward +): correct 1.25 m/s^2, this mistake gives 2.86 m/s^2 |  |
| LOM-27.3 | The heavier block always goes down. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |

**Levels.** L3: one movable pulley; L4: compound pulleys; a table block with a movable pulley; L5: wedge constraints; three-body pulley chains

**Exam relevance.** CBSE: none; NEET: low; JEE Main: high; JEE Advanced: high

## LOM-28 Connected bodies

**Skill.** Find how the tension varies along a rope that has mass, when it hangs or pulls a load.

**Intent.** Check that the student finds the tension in a rope WITH mass from what lies beyond the point.

**Must withhold (tested knowledge).** A massive rope's tension at a point equals the force needed to accelerate (and support) everything beyond that point: for a uniform rope of mass M and length L pulled by F on a smooth surface, T(x) = F(1 - x/L) at distance x from the pulled end (more generally, with a block of mass m at the far end, T(x) = F (M(1 - x/L) + m)/(M + m)); in a uniform rope hanging at rest the tension at a point equals the weight of the rope (and load) below it; only a light rope has the same tension throughout.

**May state.** rope length and mass (uniform); F; attached block mass; g

**Physical validity conditions.**
- uniform rope
- smooth surface for the pulled rope; the hanging rope at rest

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-28.0 | The tension is the same everywhere. | belief | value | executable; checked on a hand-worked case and over random valid situations | uniform rope (M_r, L) pulling a block m by F on a smooth floor; tension at x from the pulled end: correct 15 N, this mistake gives 20 N | close to the correct answer in 11% of valid situations (uniform rope (M_r, L) pulling a block m by F on a smooth floor; tension at x from the pulled end); the generator must avoid those situations |
| LOM-28.1 | Hanging rope: uses the mass above the point. | procedure | value | executable; checked on a hand-worked case and over random valid situations | uniform hanging rope (M_r, L) with load m, at rest; tension at y below the top: correct 45 N, this mistake gives 5 N |  |
| LOM-28.2 | Midpoint tension is F/2 even with a block attached. | procedure | value | executable; checked on a hand-worked case and over random valid situations | uniform rope (M_r, L) pulling a block m by F on a smooth floor; tension at x from the pulled end: correct 15 N, this mistake gives 10 N |  |

**Levels.** L3: tension at the midpoint; L4: rope plus block, tension at a fraction of the length; shape of the T-x graph

**Exam relevance.** CBSE: none; NEET: low; JEE Main: medium; JEE Advanced: low

## LOM-29 Connected bodies

**Skill.** Use Hooke's law for the spring force and interpret spring-balance readings at rest and in accelerated systems.

**Intent.** Check that the student reads a spring balance as the spring TENSION, which is not always the weight and not 2F.

**Must withhold (tested knowledge).** Spring force F = -kx, along the spring, opposing the extension or compression; a light spring has the same tension at both ends and a spring balance reads that tension, so a balance pulled by F at each end reads F (not 2F, not 0); in an accelerating system the reading is the spring tension found from Newton's second law, not the weight.

**May state.** k; extension; masses; g; 'light spring', 'light balance'

**Physical validity conditions.**
- light spring and balance
- extension within the elastic limit

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-29.0 | A balance pulled by F at each end reads 2F, or 0. | belief | value | executable; checked on a hand-worked case and over random valid situations | light balance pulled by F at each end; reading: correct 20 N, this mistake gives 40 N || light balance pulled by F at each end; reading: correct 20 N, this mistake gives 0 N |  |
| LOM-29.1 | Uses the mass in kg as a force for the extension. | slip | value | executable; checked on a hand-worked case and over random valid situations | mass m hung from a spring k; extension: correct 0.1 m, this mistake gives 0.01 m |  |
| LOM-29.2 | A spring scale in an accelerating lift reads mg. | belief | value | executable; checked on a hand-worked case and over random valid situations | spring scale holding m in a lift accelerating up at a; reading: correct 24 N, this mistake gives 20 N |  |
| LOM-29.3 | The spring force points along the displacement. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |

**Levels.** L1: F = kx; L2: balance reading at rest; L3: balance in the string between two masses over a pulley; L4: accelerating lift with a spring scale; spring between two blocks pulled together

**Exam relevance.** CBSE: medium; NEET: medium; JEE Main: medium; JEE Advanced: low

## LOM-30 Connected bodies

**Skill.** Find the accelerations just after a string, support or spring is cut in a system held at rest by strings and springs.

**Intent.** Check that the student knows a spring force cannot change instantly while a string's tension can.

**Must withhold (tested knowledge).** A spring's force cannot change instantly (its extension needs time to change), while an ideal string's tension can fall to zero at once; just after the cut, each body's acceleration is the net of the remaining forces, with spring forces unchanged, divided by its mass. E.g. two equal masses hung one below the other by a spring, the top one held by a string: when the string is cut the top mass accelerates at 2g and the lower one at 0.

**May state.** masses; arrangement; which element is cut; g; 'massless spring', 'ideal string'

**Physical validity conditions.**
- the system is at rest before the cut
- massless spring, ideal string

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-30.0 | Everything falls with g just after the cut. | belief | value | executable; checked on a hand-worked case and over random valid situations | string above m_top cut; acceleration of m_top: correct 25 m/s^2, this mistake gives 10 m/s^2 || string above m_top cut; acceleration of m_low: correct 0 m/s^2, this mistake gives 10 m/s^2 | All four beliefs give the same answers (every body at g): one question cannot tell them apart. Treated as ONE distractor ('everything falls at g'); the separate beliefs remain as teaching notes. |
| LOM-30.1 | The spring force disappears at once. | belief | value | merged (same answer as another mistake) |  | All four beliefs give the same answers (every body at g): one question cannot tell them apart. Treated as ONE distractor ('everything falls at g'); the separate beliefs remain as teaching notes. |
| LOM-30.2 | The body below the spring starts accelerating at g. | belief | value | executable; checked on a hand-worked case and over random valid situations | string above m_top cut; acceleration of m_low: correct 0 m/s^2, this mistake gives 10 m/s^2 | All four beliefs give the same answers (every body at g): one question cannot tell them apart. Treated as ONE distractor ('everything falls at g'); the separate beliefs remain as teaching notes. |
| LOM-30.3 | The top body accelerates at g. | belief | value | merged (same answer as another mistake) |  | All four beliefs give the same answers (every body at g): one question cannot tell them apart. Treated as ONE distractor ('everything falls at g'); the separate beliefs remain as teaching notes. |

**Levels.** L3: two blocks with a spring, string above cut; L4: spring cut vs string cut compared; L5: chain of three, or on an incline

**Exam relevance.** CBSE: none; NEET: low; JEE Main: high; JEE Advanced: medium

## LOM-31 Accelerating frames

**Skill.** Find the reading of a weighing scale (the normal force) or the tension in a cable for a body in a vertically accelerating lift, including free fall.

**Intent.** Check that the student finds the scale reading from the ACCELERATION's direction (inferred from speeding up or slowing down), not from the velocity.

**Must withhold (tested knowledge).** N - mg = ma with a taken positive upward, so N = m(g + a): more than mg when the acceleration is upward (moving up and speeding up, or moving down and slowing down), less when it is downward, zero in free fall. The direction of the velocity alone does not decide it. This holds while the person stays on the scale: N cannot be negative, so for a downward acceleration greater than g the person leaves the scale and it reads zero. The cable tension on a lift of mass M carrying a load m is (M + m)(g + a).

**May state.** mass; magnitude of the lift's acceleration; the motion in words; g

**Level note.** whether the acceleration's direction is stated or must be inferred from 'speeding up/slowing down' is a level choice; at L3 the inference is tested and must not be stated

**Physical validity conditions.**
- a downward acceleration is at most g (if larger, N would be negative: the person leaves the scale and it reads zero)

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-31.0 | The sign follows the velocity. | belief | value | executable; checked on a hand-worked case and over random valid situations | person m on a scale; lift moving down, slowing at |a|; reading: correct 720 N, this mistake gives 480 N |  |
| LOM-31.1 | The scale always reads the weight. | belief | value | executable; checked on a hand-worked case and over random valid situations | person m on a scale; lift moving down, slowing at |a|; reading: correct 720 N, this mistake gives 600 N |  |
| LOM-31.2 | The reading is the net force. | belief | value | executable; checked on a hand-worked case and over random valid situations | person m on a scale; lift moving down, slowing at |a|; reading: correct 720 N, this mistake gives 120 N |  |
| LOM-31.3 | A scale calibrated in kg shows newtons (or the reverse). | slip | value | executable; checked on a hand-worked case and over random valid situations | person m on a scale; lift moving down, slowing at |a|; reading: correct 720 N, this mistake gives 72 kg |  |

**Levels.** L1: upward acceleration stated; L2: downward acceleration stated; L3: direction inferred from speeding up or slowing down; L4: readings from a v-t graph of a three-phase trip; L5: a pulley or spring inside the lift

**Exam relevance.** CBSE: high; NEET: high; JEE Main: high; JEE Advanced: low

## LOM-32 Accelerating frames

**Skill.** Analyse motion seen from a frame accelerating in a straight line, by adding a pseudo-force -ma or by working in the ground frame: a pendulum in an accelerating vehicle, a block at rest on an accelerating smooth wedge, an object dropped inside an accelerating train.

**Intent.** Check that the student describes motion from an accelerating frame with a pseudo-force -ma (or consistently from the ground frame).

**Must withhold (tested knowledge).** In a frame with acceleration a every body appears to feel an extra force -ma; a bob hanging steadily in a vehicle accelerating horizontally at a tilts BACKWARD with tan(theta) = a/g and T = m sqrt(g^2 + a^2); a block stays at rest on a smooth wedge accelerating horizontally at a = g tan(theta), in the direction that presses the inclined face against the block; an object released inside the train lands (1/2) a t^2 = a h/g behind the point directly below its release point.

**May state.** the vehicle's acceleration and its direction; g; angle; 'smooth wedge'

**Physical validity conditions.**
- the frame's acceleration is constant and horizontal
- the bob hangs at a steady angle (not swinging)
- the wedge accelerates in the direction that presses its inclined face against the block

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-32.0 | The bob tilts forward, along the acceleration. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |
| LOM-32.1 | Inverts the ratio. | procedure | value | executable; checked on a hand-worked case and over random valid situations | bob in a vehicle accelerating at a; tilt angle (degrees): correct 26.6 deg, this mistake gives 63.4 deg |  |
| LOM-32.2 | Adds the pseudo-force while also working in the ground frame. | procedure | value | executable; checked on a hand-worked case and over random valid situations | bob m in a vehicle accelerating at a; tension: correct 11.2 N, this mistake gives 14.1 N |  |
| LOM-32.3 | A dropped object lands directly below its release point inside the train. | belief | value | executable; checked on a hand-worked case and over random valid situations | object released from height h in a train accelerating at a; landing offset: correct 0.5 m, this mistake gives 0 m |  |
| LOM-32.4 | The tension is still mg. | belief | value | executable; checked on a hand-worked case and over random valid situations | bob m in a vehicle accelerating at a; tension: correct 11.2 N, this mistake gives 10 N | close to the correct answer in 14% of valid situations (bob m in a vehicle accelerating at a; tension); the generator must avoid those situations |

**Levels.** L3: pendulum angle in an accelerating car; L4: wedge condition; tension; L5: combined with pulleys in an accelerating lift or car; block on an accelerating rough incline

**Exam relevance.** CBSE: none; NEET: low; JEE Main: medium; JEE Advanced: high

## LOM-33 Circular motion dynamics

**Skill.** Identify which real force, or combination, supplies the centripetal force in a circular motion, and predict the motion when it is removed.

**Intent.** Check that the student treats centripetal force as the inward part of the real forces, not as an extra force, and predicts the path when it is removed.

**Must withhold (tested knowledge).** Centripetal force is not a new kind of force: it is the inward (radial) component of the net real force (tension, friction, normal force, gravity or components of these), pointing to the centre. In non-uniform circular motion the net force also has a tangential component. If the inward force is removed and no other force acts (for example, the string breaks on a smooth horizontal table), the body moves off along the tangent in a straight line; if gravity still acts (a stone whirled in a vertical plane) its path STARTS along the tangent and then curves as a projectile. No outward (centrifugal) force acts on the body in the ground frame.

**May state.** the situation

**Physical validity conditions.**
- say whether other forces (such as gravity) still act after the string breaks

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-33.0 | An outward centrifugal force acts on the body in the ground frame. | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-33.1 | When the string breaks the stone flies radially outward. | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |
| LOM-33.2 | Centripetal force is an extra force on the free-body diagram. | belief | diagram | needs the free-body-diagram capability (K8, not built) |  |  |
| LOM-33.3 | Uniform circular motion has zero net force because the speed is constant. | belief | statement | needs the statement bank (K7, not built) |  |  |

**Levels.** L1: identify the supplying force; L2: path after release; L3: a combination of components (banked road, conical pendulum)

**Exam relevance.** CBSE: high; NEET: high; JEE Main: medium; JEE Advanced: low

## LOM-34 Circular motion dynamics

**Skill.** Compute the force needed for uniform motion in a horizontal circle (string on a smooth table, coin on a turntable, bead on a rotating rod held by a string or spring), or the limiting speed or angular speed set by a breaking tension or by friction.

**Intent.** Check that the student applies F = m v^2/r = m omega^2 r with the right radius and units, and finds the friction or strength limit.

**Must withhold (tested knowledge).** F_c = m v^2/r = m omega^2 r; a coin on a turntable stays if mu_s g >= omega^2 r, so the largest omega is sqrt(mu_s g/r), independent of the mass; a string breaks when m v^2/r exceeds its breaking tension.

**May state.** m; r (or string length); v or rev/min; mu_s; breaking tension; g

**Physical validity conditions.**
- the radius is the distance from the axis of rotation
- the body is held on its circle by friction, a string or a spring (a bead on a smooth rotating rod cannot move in a circle)
- speeds below the slipping or breaking limit when uniform motion is asked

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-34.0 | Forgets to square v or omega. | procedure | value | executable; checked on a hand-worked case and over random valid situations | mass on a string, circle of diameter d given, speed v; tension: correct 8 N, this mistake gives 2 N |  |
| LOM-34.1 | Uses the diameter (or the string length where they differ) as the radius. | procedure | value | executable; checked on a hand-worked case and over random valid situations | mass on a string, circle of diameter d given, speed v; tension: correct 8 N, this mistake gives 4 N |  |
| LOM-34.2 | Does not convert rev/min to rad/s. | slip | value | executable; checked on a hand-worked case and over random valid situations | mass m at radius r turning at N rev/min; centripetal force: correct 3.95 N, this mistake gives 360 N || mass m at radius r turning at N rev/min; centripetal force: correct 3.95 N, this mistake gives 1.42e+04 N |  |
| LOM-34.3 | The turntable limit depends on mass, or uses omega instead of omega^2. | belief | value | executable; checked on a hand-worked case and over random valid situations | coin at r on a turntable; largest angular speed: correct 6.32 rad/s, this mistake gives 40 rad/s |  |

**Levels.** L1: F = m v^2/r; L2: with omega or rev/min; L3: limiting omega on a turntable; breaking string; L4: two masses on one string on a table; which coin slips first

**Exam relevance.** CBSE: high; NEET: high; JEE Main: high; JEE Advanced: low

## LOM-35 Circular motion dynamics

**Skill.** Find the largest safe speed of a vehicle on an unbanked circular road, or the coefficient of friction it needs.

**Intent.** Check that the student sees that friction alone supplies the centripetal force on a level road, so the safe speed is independent of mass.

**Must withhold (tested knowledge).** On a level road static friction alone supplies m v^2/r, so v_max = sqrt(mu_s r g), independent of the vehicle's mass.

**May state.** r; mu_s; g; speed

**Physical validity conditions.**
- level road, no skidding (static friction)

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-35.0 | Forgets the square root. | procedure | value | executable; checked on a hand-worked case and over random valid situations | car on a level curve of radius r; largest safe speed: correct 12.6 m/s, this mistake gives 160 m/s |  |
| LOM-35.1 | A heavier car can go faster (or slower). | belief | choice | specified: the wrong option is named; needs an option set in Stage 2 |  |  |
| LOM-35.2 | Friction points outward or kinetic friction is used. | belief | statement | needs the statement bank (K7, not built) |  |  |
| LOM-35.3 | Uses the diameter. | slip | value | executable; checked on a hand-worked case and over random valid situations | car on a level curve of radius r; largest safe speed: correct 12.6 m/s, this mistake gives 17.9 m/s |  |

**Levels.** L2: v_max; L3: required mu; L4: ratios (speed doubled needs four times the radius)

**Exam relevance.** CBSE: high; NEET: high; JEE Main: medium; JEE Advanced: low

## LOM-36 Circular motion dynamics

**Skill.** Find the speed at which a banked curve needs no friction, the largest and smallest safe speeds with friction, or the banking angle needed.

**Intent.** Check that the student uses the normal force's horizontal component (and friction's, with signs) for banking.

**Must withhold (tested knowledge).** Without friction the horizontal component of the normal force supplies the centripetal force: tan(theta) = v0^2/(r g). With static friction mu_s, v_max^2 = r g (tan(theta) + mu_s)/(1 - mu_s tan(theta)) (only if mu_s tan(theta) < 1; otherwise no upper limit) and v_min^2 = r g (tan(theta) - mu_s)/(1 + mu_s tan(theta)) (v_min = 0 if mu_s >= tan(theta)); friction acts down the slope above v0 and up the slope below v0; at v0 the normal force is mg/cos(theta), not mg cos(theta).

**May state.** r; theta; mu_s; g; speed

**Physical validity conditions.**
- mu_s tan(theta) < 1 for the largest safe speed (otherwise there is no upper limit)
- tan(theta) > mu_s if a non-zero least safe speed is asked (otherwise the car can stand still)
- theta at least 20 degrees when the sine-tangent error is used (they nearly coincide at small angles)
- mu here is mu_s

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-36.0 | Uses sin(theta) instead of tan(theta). | procedure | value | executable; checked on a hand-worked case and over random valid situations | banked road, no friction needed; speed v0: correct 19.4 m/s, this mistake gives 17.3 m/s | close to the correct answer in 58% of valid situations (banked road, no friction needed; speed v0); the generator must avoid those situations |
| LOM-36.1 | Gets the friction signs wrong in the safe-speed formula. | procedure | value | executable; checked on a hand-worked case and over random valid situations | banked road with friction; largest safe speed: correct 24.8 m/s, this mistake gives 20.5 m/s || banked road with friction; largest safe speed: correct 24.8 m/s, this mistake gives 17.5 m/s | close to the correct answer in 26% of valid situations (banked road with friction; largest safe speed); the generator must avoid those situations |
| LOM-36.2 | Normal force as on a resting incline. | belief | value | executable; checked on a hand-worked case and over random valid situations | car of mass m at speed v0 on a banked road; normal force: correct 1.25e+04 N, this mistake gives 8e+03 N | close to the correct answer in 24% of valid situations (car of mass m at speed v0 on a banked road; normal force); the generator must avoid those situations |
| LOM-36.3 | Unit slips: degrees taken as radians, or km/h not converted. | slip | value | specified in words only |  |  |

**Levels.** L2: v0; L3: banking angle needed; L4: v_max or v_min with friction; L5: range of safe speeds; direction of friction at a given speed

**Exam relevance.** CBSE: high; NEET: high; JEE Main: high; JEE Advanced: medium

## LOM-37 Circular motion dynamics

**Skill.** For a bob on a string moving in a horizontal circle (conical pendulum), relate the cone angle, speed, radius, tension and period.

**Intent.** Check that the student resolves the tension of a conical pendulum and uses the cone's radius and height correctly.

**Must withhold (tested knowledge).** T cos(theta) = mg and T sin(theta) = m v^2/r with r = L sin(theta), so tan(theta) = v^2/(r g), T = mg/cos(theta), and the period is 2 pi sqrt(L cos(theta)/g): it depends on the height of the cone, L cos(theta), not on L alone.

**May state.** L; theta or r; m; g

**Physical validity conditions.**
- cone angle between 15 and 75 degrees
- string taut

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-37.0 | Takes the string length as the radius. | procedure | value | executable; checked on a hand-worked case and over random valid situations | conical pendulum; speed of the bob: correct 3.87 m/s, this mistake gives 4.16 m/s | close to the correct answer in 17% of valid situations (conical pendulum; speed of the bob); the generator must avoid those situations |
| LOM-37.1 | Takes the tension as mg. | belief | value | executable; checked on a hand-worked case and over random valid situations | conical pendulum; tension: correct 10 N, this mistake gives 5 N |  |
| LOM-37.2 | Uses the simple-pendulum period. | procedure | value | executable; checked on a hand-worked case and over random valid situations | conical pendulum; period: correct 1.4 s, this mistake gives 1.99 s | close to the correct answer in 19% of valid situations (conical pendulum; period); the generator must avoid those situations |
| LOM-37.3 | Inverts the ratio. | procedure | value | executable; checked on a hand-worked case and over random valid situations | conical pendulum; cone angle from speed v and radius r (degrees): correct 60 deg, this mistake gives 30 deg |  |

**Levels.** L3: tension or speed; L4: period or omega; L5: two conical pendulums of the same height compared

**Exam relevance.** CBSE: low; NEET: medium; JEE Main: medium; JEE Advanced: medium

## LOM-38 Circular motion dynamics

**Skill.** Find the tension or normal force at the top and bottom of a vertical circle, the least speed to complete it, and the speed at which a vehicle loses contact on a hump.

**Intent.** Check that the student writes the radial equation at the top and bottom of a vertical circle and over a hump, with the weight's correct sign.

**Must withhold (tested knowledge).** At the top T + mg = m v^2/r, at the bottom T - mg = m v^2/r; for a string the least speed at the top is sqrt(g r) (and sqrt(5 g r) at the bottom); a car over a hump of radius r has N = mg - m v^2/r and loses contact at v = sqrt(g r); in a dip N = mg + m v^2/r.

**May state.** r; m; g; the speed at the point (speed changes with height come from energy conservation: cross-chapter)

**Physical validity conditions.**
- for a string, v_top^2 >= g r (else the string goes slack)
- over a hump, v^2 < g r while the car stays in contact
- speeds at different heights linked by energy conservation (cross-chapter)

| # | Mistake | Type | Form | Status | Worked example | Notes |
|---|---|---|---|---|---|---|
| LOM-38.0 | Adds the weight at the top. | belief | value | executable; checked on a hand-worked case and over random valid situations | stone on a string at the top of a vertical circle at v; tension: correct 15 N, this mistake gives 35 N |  |
| LOM-38.1 | The least speed at the top is zero (true only for a rod). | belief | value | executable; checked on a hand-worked case and over random valid situations | least speed at the top (string): correct 3.16 m/s, this mistake gives 0 m/s |  |
| LOM-38.2 | Least speed at the bottom sqrt(4gr) or sqrt(2gr). | procedure | value | executable; checked on a hand-worked case and over random valid situations | least speed at the bottom to complete the circle (string): correct 7.07 m/s, this mistake gives 6.32 m/s || least speed at the bottom to complete the circle (string): correct 7.07 m/s, this mistake gives 4.47 m/s |  |
| LOM-38.3 | On a hump the normal force exceeds mg. | belief | value | executable; checked on a hand-worked case and over random valid situations | car of mass m over a hump of radius r at v; normal force: correct 5e+03 N, this mistake gives 1.5e+04 N |  |

**Levels.** L2: normal force on a hump or in a dip; L3: tension at top or bottom from a given speed; L4: least speed using energy (cross-chapter); L5: where the string goes slack

**Exam relevance.** CBSE: medium; NEET: high; JEE Main: high; JEE Advanced: medium
