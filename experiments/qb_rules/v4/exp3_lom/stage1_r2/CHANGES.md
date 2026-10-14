# Changes in construct map r2 against stage1/construct_map.json

Source: `astra` = flagged by Astra's review (as relayed by the owner); `r2` = found in this revision's full review of all 38 cards.

26 changes in 19 skills. New fields on every skill: intent, physical validity conditions, a type (belief / procedure / slip) and a form (value / choice / statement / diagram) for every misconception, and its operator status.

## LOM-02: statement (astra)

**Why.** The rule 'speeding up/slowing down fixes the direction of the net force' holds only for straight-line motion; on a curve the acceleration has a sideways part.

**Before.** Infer an unknown force, or compare a force with the weight, from the state of motion: constant velocity means zero net force; speeding up or slowing down fixes the direction of the net force.

**After.** Infer an unknown force, or compare a force with the weight, from the state of motion along a straight line: constant velocity means zero net force; speeding up or slowing down fixes the direction of the net force.

## LOM-02: tested_knowledge (astra)

**Why.** Added the straight-line condition, the 'air resistance negligible' condition for tension = weight, and the contrast with curved motion; 'constant speed' was used where 'constant velocity' is meant.

**Before.** Zero acceleration requires zero net force even while the body moves, so a body moving at constant velocity has its forces balanced (for example tension = weight for a load rising at constant speed). The net force points along the acceleration, and the acceleration is along the velocity when the body speeds up and against it when the body slows down; the direction of the velocity alone does not decide the direction of the net force.

**After.** For motion along a straight line: zero acceleration requires zero net force even while the body moves, so a body moving at constant velocity has its forces balanced (for example, for a load rising at constant speed on a cable with air resistance negligible, tension = weight). The net force points along the acceleration; along a straight line the acceleration is along the velocity when the body speeds up and against it when it slows down, so the direction of the velocity alone does not decide the direction of the net force. (On a curved path, constant speed does not mean zero net force: see LOM-33.)

## LOM-02: misconception LOM-02.2 (r2)

**Why.** made precise (definable wrong answer) or corrected

**Before.** At constant speed the driving force must be slightly larger than the resistance. || comparison option 'driving force > resistance' at constant velocity

**After.** At constant velocity the driving force must be slightly larger than the resistance. || comparison option 'driving force > resistance' at constant velocity

## LOM-06: tested_knowledge (r2)

**Why.** The rule holds for the net force only; a graph of one applied force with friction present gives the wrong change of velocity.

**Before.** Impulse equals the signed area under the F-t graph; the change in velocity is that area divided by the mass; areas below the time axis subtract; the final velocity is the initial velocity plus the area over m.

**After.** For a graph of the NET force on a body moving along a line: the impulse equals the signed area under the F-t graph; the change in velocity is that area divided by the mass; areas below the time axis subtract; the final velocity is the initial velocity plus the area over m.

## LOM-09: tested_knowledge (astra)

**Why.** 'Of the same kind (both contact or both gravitational)' was wrong: it would allow a normal force to be paired with a friction force. Also added 'same line' and when the pair does cancel (as internal forces of a combined system).

**Before.** Action and reaction act on different bodies, are of the same kind (both contact or both gravitational), are equal in magnitude and opposite in direction, and act at the same time; equal and opposite forces on different bodies do not cancel. The reaction to a body's weight is the body's gravitational pull on the Earth, not the normal force on the body.

**After.** Action and reaction act on different bodies, are equal in magnitude and opposite in direction, act along the same line and at the same time, and are of the same physical type: the reaction to a normal force is a normal force, to friction is friction, to a string's pull on a body is that body's pull on the string, to gravity is gravity. Because they act on different bodies they never cancel for either body; they cancel only when both bodies are treated together as one system (internal forces). The reaction to a body's weight is the body's gravitational pull on the Earth, not the normal force on the body.

## LOM-10: tested_knowledge (r2)

**Why.** The formula assumed sliding without saying so; at rest the contact force is not determined this way.

**Before.** The common acceleration is (net external force)/(total mass); the contact force at an interface equals the force needed to accelerate everything ahead of it, m_ahead x a (plus the friction on those blocks when the surface is rough); so it depends on which side is pushed, and with the same mu for all blocks it is independent of mu.

**After.** While the blocks slide: the common acceleration is (net external force)/(total mass); the contact force at an interface equals the force needed to accelerate everything ahead of it, m_ahead x a (plus the kinetic friction on those blocks when the surface is rough); so it depends on which side is pushed, and with the same mu_k for all blocks it is independent of mu_k. If the push does not exceed the total limiting friction the blocks stay at rest and the contact force depends on how static friction is shared, which is not asked.

## LOM-12: misconception LOM-12.3 (r2)

**Why.** made precise (definable wrong answer) or corrected

**Before.** Conserves the momentum of the moving part alone. || v_wrong ignoring the trolley's change

**After.** Ignores the person's (or load's) share of the initial momentum. || M V' + m (v_rel + V') = M u instead of (M + m) u

## LOM-14: tested_knowledge (r2)

**Why.** 'Only' listed too narrowly (buoyancy and drag occur when stated) and did not say that a normal force exists only where the body presses on a surface.

**Before.** The forces on a body are only: its weight (down); a normal force from each surface it touches (perpendicular to that surface, pushing); friction along each rough contact (opposing relative motion or its tendency); a tension along each attached string (pulling away from the body); spring forces; and stated applied forces. There is no 'force of motion', and in an inertial frame no separate centripetal or centrifugal force.

**After.** The forces on a body in this chapter's situations are: its weight (down); a normal force from each surface it presses on (perpendicular to that surface, pushing, zero if the body is about to leave it); friction along each rough contact (opposing relative motion or its tendency); a tension along each attached string (pulling away from the body); spring forces; buoyancy or drag only when stated; and stated applied forces. Each force has an agent. There is no 'force of motion', and in an inertial frame no separate centripetal or centrifugal force.

## LOM-17: tested_knowledge (r2)

**Why.** 'Friction equals the applied force' holds only for a horizontal force; at an angle it equals the horizontal component and N changes.

**Before.** Static friction adjusts to the applied force up to its limit mu_s N; if the applied force does not exceed mu_s N the body stays at rest and the friction equals the applied force (not mu_s N); once sliding, kinetic friction mu_k N acts, usually smaller than mu_s N, and a = (F - mu_k N)/m.

**After.** For a horizontal applied force on a level surface: static friction adjusts to the applied force up to its limit mu_s N; if the applied force does not exceed mu_s N the body stays at rest and the friction equals the applied force (not mu_s N); once sliding, kinetic friction mu_k N acts, usually smaller than mu_s N, and a = (F - mu_k N)/m. (For a force at an angle the normal force changes: LOM-18.)

## LOM-18: tested_knowledge (astra)

**Why.** Added the lift-off condition, stated precisely what 'pulling is easier than pushing' means (the force to start sliding), the push that can never start motion, the conditions for N = mg cos(theta), and that the friction on a held block equals mg.

**Before.** The normal force is whatever the perpendicular balance requires: pulled at theta above the horizontal N = mg - F sin(theta); pushed at theta below the horizontal N = mg + F sin(theta), so pulling is easier than pushing; on an incline N = mg cos(theta); a block pressed against a vertical wall by a horizontal F has N = F and is held up by friction only if mu_s F >= mg.

**After.** The normal force is whatever the perpendicular balance requires. Pulled at theta above the horizontal, N = mg - F sin(theta) (while F sin(theta) < mg); pushed at theta below the horizontal, N = mg + F sin(theta). For the same angle and mu_s, the force needed to START sliding is smaller when pulling, mu_s mg/(cos theta + mu_s sin theta), than when pushing, mu_s mg/(cos theta - mu_s sin theta), and a push cannot start the body at all if tan(theta) >= 1/mu_s. On a fixed incline with no other perpendicular force, N = mg cos(theta). A block pressed against a vertical wall by a horizontal F has N = F; it is held if mu_s F >= mg, and then the static friction equals mg, not mu_s F.

## LOM-18: misconception LOM-18.4 (added) (astra)

**Why.** missing misconception

**Before.** 

**After.** Static friction on the held block equals mu_s F (its maximum). || f_wrong = mu_s F

## LOM-21: tested_knowledge (r2)

**Why.** The two force conditions did not say which coefficient applies (kinetic for steady sliding, static for 'just prevents').

**Before.** A body at rest stays if tan theta <= mu_s (angle of repose: tan theta_r = mu_s), and then f = mg sin(theta), not mu mg cos(theta); sliding down, a = g(sin theta - mu_k cos theta); moving up, the deceleration is g(sin theta + mu_k cos theta), because friction opposes the relative motion; a force along the incline moves it up at constant speed if F = mg(sin theta + mu cos theta) and just prevents sliding down if F = mg(sin theta - mu cos theta).

**After.** A body at rest stays if tan(theta) <= mu_s (angle of repose: tan(theta_r) = mu_s), and then the static friction is mg sin(theta), not mu_s mg cos(theta); sliding down, a = g(sin(theta) - mu_k cos(theta)); moving up, the deceleration is g(sin(theta) + mu_k cos(theta)), because friction opposes the relative motion; a force along the incline moves the body up at constant speed if F = mg(sin(theta) + mu_k cos(theta)), and just prevents it sliding down if F = mg(sin(theta) - mu_s cos(theta)) (only needed when tan(theta) > mu_s).

## LOM-22: tested_knowledge (r2)

**Why.** 'When walking or driving, friction points forward' is true only while pushing off or accelerating; it reverses when braking.

**Before.** Friction opposes the relative motion (or its tendency) of the two surfaces, not the motion relative to the ground: on an accelerating truck static friction on the box points forward and can give it at most mu_s g; when walking or driving, the ground's friction on the foot or driving wheel points forward.

**After.** Friction opposes the relative motion (or its tendency) of the two surfaces, not the motion relative to the ground: on an accelerating truck static friction on the box points forward and can give it at most mu_s g; when a person pushes off while walking, or a car accelerates with its driven wheels rolling without slipping, the ground's static friction on the foot or driving wheel points forward; when braking it points backward.

## LOM-23: tested_knowledge (astra)

**Why.** Compared kinetic friction with 'static friction', which can take any value up to its limit; a statement built on it could be false. Now compared with LIMITING static friction; added speed independence and the 'same load and surfaces' qualifier for rolling.

**Before.** Limiting friction is proportional to the normal force and nearly independent of the apparent area of contact; usually mu_k < mu_s; mu depends on the pair of surfaces and can exceed 1; rolling friction is much smaller than sliding friction; lubricants, ball bearings and air cushions reduce friction; friction is needed for walking and braking.

**After.** Limiting static friction mu_s N and kinetic friction mu_k N are proportional to the normal force and nearly independent of the apparent area of contact; kinetic friction is roughly independent of speed at ordinary speeds; usually mu_k < mu_s, so kinetic friction is less than LIMITING static friction (static friction itself can be anything from zero up to mu_s N, so 'static friction is larger than kinetic friction' is not true in general); mu depends on the pair of surfaces and can exceed 1; for the same load and surfaces rolling resistance is usually much smaller than sliding friction; lubricants, ball bearings and air cushions reduce friction; friction is needed for walking and braking.

## LOM-23: misconception LOM-23.1 (astra)

**Why.** made precise (definable wrong answer) or corrected

**Before.** Kinetic friction is greater than or equal to static friction. || non-computable

**After.** Kinetic friction is greater than limiting static friction (it is harder to keep a body sliding than to start it). || non-computable

## LOM-23: misconception LOM-23.4 (added) (r2)

**Why.** missing misconception

**Before.** 

**After.** Static friction always has its largest value, mu_s N. || non-computable (statement; see LOM-17 for the computed form)

## LOM-26: tested_knowledge (r2)

**Why.** Named which coefficient applies in each condition.

**Before.** Both bodies have the same magnitude of acceleration; a = (net driving force along the string)/(total mass): Atwood a = (m2 - m1) g/(m1 + m2), T = 2 m1 m2 g/(m1 + m2); table and hanging block, a = (m2 - mu m1) g/(m1 + m2) if m2 g > mu_s m1 g, otherwise at rest with T = m2 g; while the hanging body accelerates downward the tension is less than its weight; the force on the pulley is the vector sum of the two string tensions (2T for parallel strings, sqrt(2) T for perpendicular ones).

**After.** Both bodies have the same magnitude of acceleration; a = (net driving force along the string)/(total mass): Atwood a = (m2 - m1) g/(m1 + m2), T = 2 m1 m2 g/(m1 + m2); table and hanging block, a = (m2 - mu_k m1) g/(m1 + m2) if m2 g > mu_s m1 g, otherwise at rest with T = m2 g; while the hanging body accelerates downward the tension is less than its weight; the force on the pulley is the vector sum of the two string tensions (2T for parallel strings, sqrt(2) T for perpendicular ones).

## LOM-28: tested_knowledge (r2)

**Why.** Stated 'at rest' for the hanging case and the general form with a block attached (which the misconceptions already used).

**Before.** A massive rope's tension at a point equals the force needed to accelerate (and support) everything beyond that point: for a uniform rope of mass M and length L pulled by F on a smooth surface, T(x) = F(1 - x/L) at distance x from the pulled end; in a hanging uniform rope the tension at a point equals the weight of the rope (and load) below it; only a light rope has the same tension throughout.

**After.** A massive rope's tension at a point equals the force needed to accelerate (and support) everything beyond that point: for a uniform rope of mass M and length L pulled by F on a smooth surface, T(x) = F(1 - x/L) at distance x from the pulled end (more generally, with a block of mass m at the far end, T(x) = F (M(1 - x/L) + m)/(M + m)); in a uniform rope hanging at rest the tension at a point equals the weight of the rope (and load) below it; only a light rope has the same tension throughout.

## LOM-30: misconceptions LOM-30.0, LOM-30.1, LOM-30.2, LOM-30.3 merged (r2)

**Why.** All four beliefs give the same answers (every body at g): one question cannot tell them apart. Treated as ONE distractor ('everything falls at g'); the separate beliefs remain as teaching notes.

**Before.** listed as separate computable misconceptions

**After.** one distractor; the separate beliefs kept as teaching notes

## LOM-31: tested_knowledge (astra)

**Why.** Added that N cannot be negative (downward acceleration greater than g) and the cable tension, which the skill statement mentioned but the tested knowledge did not cover.

**Before.** N - mg = ma with a taken positive upward, so N = m(g + a): more than mg when the acceleration is upward (moving up and speeding up, or moving down and slowing down), less when it is downward, zero in free fall. The direction of the velocity alone does not decide it.

**After.** N - mg = ma with a taken positive upward, so N = m(g + a): more than mg when the acceleration is upward (moving up and speeding up, or moving down and slowing down), less when it is downward, zero in free fall. The direction of the velocity alone does not decide it. This holds while the person stays on the scale: N cannot be negative, so for a downward acceleration greater than g the person leaves the scale and it reads zero. The cable tension on a lift of mass M carrying a load m is (M + m)(g + a).

## LOM-32: tested_knowledge (r2)

**Why.** The wedge condition did not say which way the wedge must accelerate; the bob must hang steadily (not swing).

**Before.** In a frame with acceleration a every body appears to feel an extra force -ma; a bob hanging in a vehicle accelerating horizontally at a tilts BACKWARD with tan(theta) = a/g and T = m sqrt(g^2 + a^2); a block stays at rest on a smooth wedge accelerating horizontally when a = g tan(theta); an object released inside the train lands (1/2) a t^2 behind the point directly below its release point.

**After.** In a frame with acceleration a every body appears to feel an extra force -ma; a bob hanging steadily in a vehicle accelerating horizontally at a tilts BACKWARD with tan(theta) = a/g and T = m sqrt(g^2 + a^2); a block stays at rest on a smooth wedge accelerating horizontally at a = g tan(theta), in the direction that presses the inclined face against the block; an object released inside the train lands (1/2) a t^2 = a h/g behind the point directly below its release point.

## LOM-33: tested_knowledge (astra)

**Why.** 'Moves off along the tangent' is true only if no other force acts; with gravity the path only starts along the tangent. Also stated that centripetal force is the radial component of the net force (non-uniform motion has a tangential part).

**Before.** Centripetal force is not a new kind of force: it is the net inward component of the real forces (tension, friction, normal force, gravity or components of these), pointing to the centre; if it vanishes the body moves off along the tangent; no outward (centrifugal) force acts on the body in the ground frame.

**After.** Centripetal force is not a new kind of force: it is the inward (radial) component of the net real force (tension, friction, normal force, gravity or components of these), pointing to the centre. In non-uniform circular motion the net force also has a tangential component. If the inward force is removed and no other force acts (for example, the string breaks on a smooth horizontal table), the body moves off along the tangent in a straight line; if gravity still acts (a stone whirled in a vertical plane) its path STARTS along the tangent and then curves as a projectile. No outward (centrifugal) force acts on the body in the ground frame.

## LOM-34: statement (r2)

**Why.** A bead on a SMOOTH rotating rod cannot stay on a circle (nothing pushes it inward); it must be held by a string, spring or friction.

**Before.** Compute the force needed for uniform motion in a horizontal circle (string on a smooth table, coin on a turntable, bead on a rotating rod), or the limiting speed or angular speed set by a breaking tension or by friction.

**After.** Compute the force needed for uniform motion in a horizontal circle (string on a smooth table, coin on a turntable, bead on a rotating rod held by a string or spring), or the limiting speed or angular speed set by a breaking tension or by friction.

## LOM-36: tested_knowledge (astra)

**Why.** Added the conditions under which v_max and v_min exist, the direction of friction above and below v0, and that the coefficient is the static one.

**Before.** Without friction the horizontal component of the normal force supplies the centripetal force: tan theta = v0^2/(r g); with friction v_max^2 = r g (tan theta + mu)/(1 - mu tan theta) and v_min^2 = r g (tan theta - mu)/(1 + mu tan theta); at v0 the normal force is mg/cos(theta), not mg cos(theta).

**After.** Without friction the horizontal component of the normal force supplies the centripetal force: tan(theta) = v0^2/(r g). With static friction mu_s, v_max^2 = r g (tan(theta) + mu_s)/(1 - mu_s tan(theta)) (only if mu_s tan(theta) < 1; otherwise no upper limit) and v_min^2 = r g (tan(theta) - mu_s)/(1 + mu_s tan(theta)) (v_min = 0 if mu_s >= tan(theta)); friction acts down the slope above v0 and up the slope below v0; at v0 the normal force is mg/cos(theta), not mg cos(theta).

## LOM-36: misconception LOM-36.1 (astra)

**Why.** made precise (definable wrong answer) or corrected

**Before.** Gets the friction signs wrong. || v_wrong from (tan theta + mu)/(1 + mu tan theta) and similar

**After.** Gets the friction signs wrong in the safe-speed formula. || v_wrong = sqrt(r g (tan + mu)/(1 + mu tan)) or sqrt(r g (tan - mu)/(1 - mu tan))

## LOM-36: misconception LOM-36.3 (astra)

**Why.** made precise (definable wrong answer) or corrected

**Before.** Degrees/radians or km/h conversion slips. || theta_wrong, v_wrong

**After.** Unit slips: degrees taken as radians, or km/h not converted. || slip, not a misconception: use sparingly and never as the main distractor
