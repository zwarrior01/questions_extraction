"""Stage 1 revision (r2) of the Laws of Motion construct map: every change, per skill, with its reason.

The original map (stage1/construct_data.py, unchanged) is loaded and these revisions are applied by build_r2.py, so the
original and every change stay visible. New fields for every skill:
  intent     what a question on this skill is for, in plain words (the reasoning it should make the student show)
  validity   physical-validity conditions a question's situation and numbers must satisfy (generator constraints)
  mis_types  one letter per misconception: b = belief (a wrong idea about physics), p = procedure (a method error by a
             student who may hold the right idea), s = slip (arithmetic, unit or reading error)
  mis_forms  one letter per misconception: v = a wrong VALUE (numeric option), c = a wrong CHOICE (direction,
             comparison, decision or path option), t = a false STATEMENT (needs a checked statement bank), d = a wrong
             DIAGRAM (needs a free-body-diagram capability)
Corrections (`fix`) replace a field's text; `mis_fix` replaces misconception text; `mis_add` appends; `mis_merge`
records misconceptions that give the same wrong answer and so cannot be told apart by one question.
Every `fix` has a `why`, and `source` says whether Astra's review flagged it ("astra") or this revision found it ("r2").
"""

R = {}


def rev(sid, intent, validity, mis_types, mis_forms, fix=None, mis_fix=None, mis_add=None, mis_merge=None):
    R[sid] = {"intent": intent, "validity": validity, "mis_types": mis_types, "mis_forms": mis_forms, "fix": fix or [],
              "mis_fix": mis_fix or {}, "mis_add": mis_add or [], "mis_merge": mis_merge or []}


rev("LOM-01", "Check that the student predicts motion from the first law instead of believing that motion needs a force.",
    ["the object is not attached to the vehicle and friction between them is negligible (or the object hangs freely)",
     "the vehicle's change of motion is sudden"],
    "bbbb", "tctt")

rev("LOM-02", "Check that the student decides the direction of the net force from the ACCELERATION (speeding up or slowing down), not from the direction of the velocity.",
    ["the motion is along a straight line", "for a downward acceleration its size is less than g", "air resistance is negligible unless it is given as a force"],
    "bbb", "cvc",
    fix=[("statement", "Infer an unknown force, or compare a force with the weight, from the state of motion along a straight line: constant velocity means zero net force; speeding up or slowing down fixes the direction of the net force.",
          "astra", "The rule 'speeding up/slowing down fixes the direction of the net force' holds only for straight-line motion; on a curve the acceleration has a sideways part."),
         ("tested_knowledge", "For motion along a straight line: zero acceleration requires zero net force even while the body moves, so a body moving at constant velocity has its forces balanced (for example, for a load rising at constant speed on a cable with air resistance negligible, tension = weight). The net force points along the acceleration; along a straight line the acceleration is along the velocity when the body speeds up and against it when it slows down, so the direction of the velocity alone does not decide the direction of the net force. (On a curved path, constant speed does not mean zero net force: see LOM-33.)",
          "astra", "Added the straight-line condition, the 'air resistance negligible' condition for tension = weight, and the contrast with curved motion; 'constant speed' was used where 'constant velocity' is meant.")],
    mis_fix={2: ("At constant velocity the driving force must be slightly larger than the resistance.", "comparison option 'driving force > resistance' at constant velocity")})

rev("LOM-03", "Check that the student uses the NET force (vector sum of all forces) and the mass, not one applied force or the weight.",
    ["all forces on the body are given or determinable", "for a sliding body F exceeds the kinetic friction if a positive acceleration is asked",
     "for two non-parallel forces the angle between them is between 20 and 160 degrees, or adding magnitudes is too close to the key"],
    "pbpb", "vvvc")

rev("LOM-04", "Check that the student treats momentum change as a VECTOR difference (reversal, oblique bounce, turn).",
    ["rebound speed not greater than the incoming speed unless energy is supplied", "oblique angle between 10 and 80 degrees and not 45 (sine and cosine coincide)",
     "angle of turn not 90 degrees when the half-angle error is used"],
    "bpsp", "vvvv")

rev("LOM-05", "Check that the student links average force to the CHANGE of momentum and the contact time, including a rebound.",
    ["contact time realistic (milliseconds to tenths of a second)", "rebound speed not greater than the incoming speed"],
    "ppbs", "vvtv")

rev("LOM-06", "Check that the student reads impulse as the signed AREA under a net-force-time graph and adds it to the initial momentum.",
    ["the graph is of the NET force on the body", "the graph is made of straight segments with values readable at grid points",
     "the initial velocity is not zero when the 'ignores the initial velocity' error is used"],
    "pbsp", "vvvv",
    fix=[("tested_knowledge", "For a graph of the NET force on a body moving along a line: the impulse equals the signed area under the F-t graph; the change in velocity is that area divided by the mass; areas below the time axis subtract; the final velocity is the initial velocity plus the area over m.",
          "r2", "The rule holds for the net force only; a graph of one applied force with friction present gives the wrong change of velocity.")])

rev("LOM-07", "Check that the student finds force as the RATE of change of momentum (derivative or slope), not momentum divided by time.",
    ["p(t) includes a constant term (otherwise 'p/t' and 'dropped power factor' give the same value)", "the instant asked is not t = 0"],
    "psbb", "vvvt")

rev("LOM-08", "Check that the student finds force as the rate of momentum transfer when mass flows (bullets, jets, belts, rockets).",
    ["rates are realistic (for example at most about 1000 bullets per minute)", "a jet is stopped, not rebounded, unless the rebound is stated"],
    "psp b".replace(" ", ""), "vvvv")

rev("LOM-09", "Check that the student identifies action-reaction pairs (different bodies, same type of force) and does not confuse them with balanced forces on one body.",
    ["forces are contact or gravitational (the syllabus cases)", "the bodies involved are named"],
    "bbbb", "cvtt",
    fix=[("tested_knowledge", "Action and reaction act on different bodies, are equal in magnitude and opposite in direction, act along the same line and at the same time, and are of the same physical type: the reaction to a normal force is a normal force, to friction is friction, to a string's pull on a body is that body's pull on the string, to gravity is gravity. Because they act on different bodies they never cancel for either body; they cancel only when both bodies are treated together as one system (internal forces). The reaction to a body's weight is the body's gravitational pull on the Earth, not the normal force on the body.",
          "astra", "'Of the same kind (both contact or both gravitational)' was wrong: it would allow a normal force to be paired with a friction force. Also added 'same line' and when the pair does cancel (as internal forces of a combined system).")])

rev("LOM-10", "Check that the student finds the contact force as the force needed to accelerate (and drag) the blocks AHEAD of the interface.",
    ["the blocks slide (the push exceeds the total limiting friction)", "one common coefficient of friction, or smooth"],
    "bppb", "vvvc",
    fix=[("tested_knowledge", "While the blocks slide: the common acceleration is (net external force)/(total mass); the contact force at an interface equals the force needed to accelerate everything ahead of it, m_ahead x a (plus the kinetic friction on those blocks when the surface is rough); so it depends on which side is pushed, and with the same mu_k for all blocks it is independent of mu_k. If the push does not exceed the total limiting friction the blocks stay at rest and the contact force depends on how static friction is shared, which is not asked.",
          "r2", "The formula assumed sliding without saying so; at rest the contact force is not determined this way.")])

rev("LOM-11", "Check that the student conserves total momentum (a vector) in recoil and explosions.",
    ["external forces negligible during the short event", "for three fragments, two directions are given so the third is determined"],
    "bbpp", "vvvv")

rev("LOM-12", "Check that the student conserves momentum only along a force-free direction and uses ground-frame velocities.",
    ["no horizontal external force (smooth track)", "a velocity relative to the trolley is stated as relative to the trolley AFTER the event"],
    "bppp", "vvvv",
    mis_fix={3: ("Ignores the person's (or load's) share of the initial momentum.", "M V' + m (v_rel + V') = M u instead of (M + m) u")})

rev("LOM-13", "Check that the student separates internal from external forces for a chosen system.",
    ["the system boundary is stated", "frictionless surfaces where momentum conservation is asked"],
    "bpbb", "tvtt")

rev("LOM-14", "Check that the student draws only real forces, each exerted ON the body BY an identified agent, in the right direction.",
    ["every force has an agent (another body, a surface, a string, a spring or the Earth)", "a normal force only where the body presses on a surface, pushing, perpendicular to it, and not negative",
     "friction only at a rough contact, parallel to the surface, at most mu_s N while static", "tension only along an attached string, pulling away from the body",
     "the net force agrees with the stated motion (zero at rest or at constant velocity)", "no centripetal, centrifugal or 'force of motion' arrow in a ground-frame diagram"],
    "bbbbbp", "dddddd",
    fix=[("tested_knowledge", "The forces on a body in this chapter's situations are: its weight (down); a normal force from each surface it presses on (perpendicular to that surface, pushing, zero if the body is about to leave it); friction along each rough contact (opposing relative motion or its tendency); a tension along each attached string (pulling away from the body); spring forces; buoyancy or drag only when stated; and stated applied forces. Each force has an agent. There is no 'force of motion', and in an inertial frame no separate centripetal or centrifugal force.",
          "r2", "'Only' listed too narrowly (buoyancy and drag occur when stated) and did not say that a normal force exists only where the body presses on a surface.")])

rev("LOM-15", "Check that the student resolves forces on a particle at rest (components, Lami or a closed triangle) instead of sharing the weight.",
    ["the knot or particle is at rest", "strings light", "angles between 10 and 75 degrees from the vertical, and not 45 when the sine-cosine swap is used", "unequal angles when Lami's adjacent-angle error is used"],
    "bppp", "vvvv")

rev("LOM-16", "Check that the student finds a resultant or equilibrant as a vector sum and knows that removing one force of a balanced set leaves its reverse.",
    ["the original set is in equilibrium"],
    "bpb", "vvc")

rev("LOM-17", "Check that the student treats static friction as ADJUSTABLE up to its limit, and decides whether the body moves before computing.",
    ["the applied force is horizontal on a level surface", "mu_k is less than mu_s"],
    "bppb", "vvvv",
    fix=[("tested_knowledge", "For a horizontal applied force on a level surface: static friction adjusts to the applied force up to its limit mu_s N; if the applied force does not exceed mu_s N the body stays at rest and the friction equals the applied force (not mu_s N); once sliding, kinetic friction mu_k N acts, usually smaller than mu_s N, and a = (F - mu_k N)/m. (For a force at an angle the normal force changes: LOM-18.)",
          "r2", "'Friction equals the applied force' holds only for a horizontal force; at an angle it equals the horizontal component and N changes.")])

rev("LOM-18", "Check that the student finds the normal force from the perpendicular balance instead of assuming N = mg.",
    ["for a pull at an angle, F sin(theta) < mg (otherwise the body lifts off)", "for a push at an angle, tan(theta) < 1/mu_s if motion is to be possible",
     "for a block held on a wall, mu_s F >= mg", "on an incline, no other force with a perpendicular component and the incline fixed"],
    "bppbb", "vvvvv",
    fix=[("tested_knowledge", "The normal force is whatever the perpendicular balance requires. Pulled at theta above the horizontal, N = mg - F sin(theta) (while F sin(theta) < mg); pushed at theta below the horizontal, N = mg + F sin(theta). For the same angle and mu_s, the force needed to START sliding is smaller when pulling, mu_s mg/(cos theta + mu_s sin theta), than when pushing, mu_s mg/(cos theta - mu_s sin theta), and a push cannot start the body at all if tan(theta) >= 1/mu_s. On a fixed incline with no other perpendicular force, N = mg cos(theta). A block pressed against a vertical wall by a horizontal F has N = F; it is held if mu_s F >= mg, and then the static friction equals mg, not mu_s F.",
          "astra", "Added the lift-off condition, stated precisely what 'pulling is easier than pushing' means (the force to start sliding), the push that can never start motion, the conditions for N = mg cos(theta), and that the friction on a held block equals mg.")],
    mis_add=[("Static friction on the held block equals mu_s F (its maximum).", "f_wrong = mu_s F")])

rev("LOM-19", "Check that the student sees that a pull angled upward lowers the normal force, and finds the best angle (tan theta = mu).",
    ["mu_s between 0.3 and 1.0 and not near 1 (then 45 degrees is almost the best angle)",
     "prefer asking for the ANGLE; when asking for the least force use mu_s of at least 0.5 (for small mu the wrong forces are within 5% of the key)"],
    "bbs", "vvv")

rev("LOM-20", "Check that the student finds the deceleration mu_k g (independent of mass) and the stopping distance.",
    ["level surface", "mu_k less than mu_s when both are given"],
    "sbsp", "vcvv")

rev("LOM-21", "Check that the student decides first whether the block slides, and gives friction the direction that opposes the relative motion on an incline.",
    ["for 'slides down', tan(theta) > mu_s; for 'stays at rest', tan(theta) <= mu_s", "for a body projected up, tan(theta) > mu_k if the 'friction up the slope' error is used"],
    "bppbb", "vvvvc",
    fix=[("tested_knowledge", "A body at rest stays if tan(theta) <= mu_s (angle of repose: tan(theta_r) = mu_s), and then the static friction is mg sin(theta), not mu_s mg cos(theta); sliding down, a = g(sin(theta) - mu_k cos(theta)); moving up, the deceleration is g(sin(theta) + mu_k cos(theta)), because friction opposes the relative motion; a force along the incline moves the body up at constant speed if F = mg(sin(theta) + mu_k cos(theta)), and just prevents it sliding down if F = mg(sin(theta) - mu_s cos(theta)) (only needed when tan(theta) > mu_s).",
          "r2", "The two force conditions did not say which coefficient applies (kinetic for steady sliding, static for 'just prevents').")])

rev("LOM-22", "Check that the student gives static friction the direction that opposes the TENDENCY of relative motion, including when friction drives the motion.",
    ["the box does not slip unless slipping is asked", "mu_k less than mu_s"],
    "bppb", "cvvt",
    fix=[("tested_knowledge", "Friction opposes the relative motion (or its tendency) of the two surfaces, not the motion relative to the ground: on an accelerating truck static friction on the box points forward and can give it at most mu_s g; when a person pushes off while walking, or a car accelerates with its driven wheels rolling without slipping, the ground's static friction on the foot or driving wheel points forward; when braking it points backward.",
          "r2", "'When walking or driving, friction points forward' is true only while pushing off or accelerating; it reverses when braking.")])

rev("LOM-23", "Check that the student knows the empirical laws of friction precisely, especially kinetic vs LIMITING static friction.",
    ["statements compare kinetic friction with LIMITING (maximum) static friction, never with 'static friction' in general"],
    "bbbbb", "ttttt",
    fix=[("tested_knowledge", "Limiting static friction mu_s N and kinetic friction mu_k N are proportional to the normal force and nearly independent of the apparent area of contact; kinetic friction is roughly independent of speed at ordinary speeds; usually mu_k < mu_s, so kinetic friction is less than LIMITING static friction (static friction itself can be anything from zero up to mu_s N, so 'static friction is larger than kinetic friction' is not true in general); mu depends on the pair of surfaces and can exceed 1; for the same load and surfaces rolling resistance is usually much smaller than sliding friction; lubricants, ball bearings and air cushions reduce friction; friction is needed for walking and braking.",
          "astra", "Compared kinetic friction with 'static friction', which can take any value up to its limit; a statement built on it could be false. Now compared with LIMITING static friction; added speed independence and the 'same load and surfaces' qualifier for rolling.")],
    mis_fix={1: ("Kinetic friction is greater than limiting static friction (it is harder to keep a body sliding than to start it).", "non-computable")},
    mis_add=[("Static friction always has its largest value, mu_s N.", "non-computable (statement; see LOM-17 for the computed form)")])

rev("LOM-24", "Check that the student tests the 'move together' assumption against the friction limit between two stacked blocks.",
    ["the normal force between the blocks is m_top g (no vertical applied force)", "smooth floor unless a ground coefficient is given", "mu_k less than mu_s"],
    "pbbp", "vvcv")

rev("LOM-25", "Check that the student finds a string tension as the force needed for everything BEHIND the string.",
    ["the blocks slide (the pull exceeds the total limiting friction)", "unequal masses when the 'equal shares' error is used",
     "the 'ignores friction' error only for acceleration items: with one common mu the tension does not depend on friction"],
    "bpbp", "vvvv")

rev("LOM-26", "Check that the student treats bodies on one string as one system with a common acceleration, and checks first whether friction holds them.",
    ["light string, light frictionless pulley", "for the 'held' case, m2 <= mu_s m1 on the table", "mu_k less than mu_s"],
    "bppbp", "vvvvv",
    fix=[("tested_knowledge", "Both bodies have the same magnitude of acceleration; a = (net driving force along the string)/(total mass): Atwood a = (m2 - m1) g/(m1 + m2), T = 2 m1 m2 g/(m1 + m2); table and hanging block, a = (m2 - mu_k m1) g/(m1 + m2) if m2 g > mu_s m1 g, otherwise at rest with T = m2 g; while the hanging body accelerates downward the tension is less than its weight; the force on the pulley is the vector sum of the two string tensions (2T for parallel strings, sqrt(2) T for perpendicular ones).",
          "r2", "Named which coefficient applies in each condition.")])

rev("LOM-27", "Check that the student writes the string-length constraint between accelerations instead of assuming they are equal.",
    ["light pulleys and strings", "2m differs from M (otherwise the system stays at rest)", "the direction of motion is found, not stated"],
    "bppb", "vvvc")

rev("LOM-28", "Check that the student finds the tension in a rope WITH mass from what lies beyond the point.",
    ["uniform rope", "smooth surface for the pulled rope; the hanging rope at rest"],
    "bpp", "vvv",
    fix=[("tested_knowledge", "A massive rope's tension at a point equals the force needed to accelerate (and support) everything beyond that point: for a uniform rope of mass M and length L pulled by F on a smooth surface, T(x) = F(1 - x/L) at distance x from the pulled end (more generally, with a block of mass m at the far end, T(x) = F (M(1 - x/L) + m)/(M + m)); in a uniform rope hanging at rest the tension at a point equals the weight of the rope (and load) below it; only a light rope has the same tension throughout.",
          "r2", "Stated 'at rest' for the hanging case and the general form with a block attached (which the misconceptions already used).")])

rev("LOM-29", "Check that the student reads a spring balance as the spring TENSION, which is not always the weight and not 2F.",
    ["light spring and balance", "extension within the elastic limit"],
    "bsbb", "vvvc")

rev("LOM-30", "Check that the student knows a spring force cannot change instantly while a string's tension can.",
    ["the system is at rest before the cut", "massless spring, ideal string"],
    "bbbb", "vvvv",
    mis_merge=[([0, 1, 2, 3], "All four beliefs give the same answers (every body at g): one question cannot tell them apart. Treated as ONE distractor ('everything falls at g'); the separate beliefs remain as teaching notes.")])

rev("LOM-31", "Check that the student finds the scale reading from the ACCELERATION's direction (inferred from speeding up or slowing down), not from the velocity.",
    ["a downward acceleration is at most g (if larger, N would be negative: the person leaves the scale and it reads zero)"],
    "bbbs", "vvvv",
    fix=[("tested_knowledge", "N - mg = ma with a taken positive upward, so N = m(g + a): more than mg when the acceleration is upward (moving up and speeding up, or moving down and slowing down), less when it is downward, zero in free fall. The direction of the velocity alone does not decide it. This holds while the person stays on the scale: N cannot be negative, so for a downward acceleration greater than g the person leaves the scale and it reads zero. The cable tension on a lift of mass M carrying a load m is (M + m)(g + a).",
          "astra", "Added that N cannot be negative (downward acceleration greater than g) and the cable tension, which the skill statement mentioned but the tested knowledge did not cover.")])

rev("LOM-32", "Check that the student describes motion from an accelerating frame with a pseudo-force -ma (or consistently from the ground frame).",
    ["the frame's acceleration is constant and horizontal", "the bob hangs at a steady angle (not swinging)",
     "the wedge accelerates in the direction that presses its inclined face against the block"],
    "bppbb", "cvvvv",
    fix=[("tested_knowledge", "In a frame with acceleration a every body appears to feel an extra force -ma; a bob hanging steadily in a vehicle accelerating horizontally at a tilts BACKWARD with tan(theta) = a/g and T = m sqrt(g^2 + a^2); a block stays at rest on a smooth wedge accelerating horizontally at a = g tan(theta), in the direction that presses the inclined face against the block; an object released inside the train lands (1/2) a t^2 = a h/g behind the point directly below its release point.",
          "r2", "The wedge condition did not say which way the wedge must accelerate; the bob must hang steadily (not swing).")])

rev("LOM-33", "Check that the student treats centripetal force as the inward part of the real forces, not as an extra force, and predicts the path when it is removed.",
    ["say whether other forces (such as gravity) still act after the string breaks"],
    "bbbb", "tcdt",
    fix=[("tested_knowledge", "Centripetal force is not a new kind of force: it is the inward (radial) component of the net real force (tension, friction, normal force, gravity or components of these), pointing to the centre. In non-uniform circular motion the net force also has a tangential component. If the inward force is removed and no other force acts (for example, the string breaks on a smooth horizontal table), the body moves off along the tangent in a straight line; if gravity still acts (a stone whirled in a vertical plane) its path STARTS along the tangent and then curves as a projectile. No outward (centrifugal) force acts on the body in the ground frame.",
          "astra", "'Moves off along the tangent' is true only if no other force acts; with gravity the path only starts along the tangent. Also stated that centripetal force is the radial component of the net force (non-uniform motion has a tangential part).")])

rev("LOM-34", "Check that the student applies F = m v^2/r = m omega^2 r with the right radius and units, and finds the friction or strength limit.",
    ["the radius is the distance from the axis of rotation", "the body is held on its circle by friction, a string or a spring (a bead on a smooth rotating rod cannot move in a circle)",
     "speeds below the slipping or breaking limit when uniform motion is asked"],
    "ppsb", "vvvv",
    fix=[("statement", "Compute the force needed for uniform motion in a horizontal circle (string on a smooth table, coin on a turntable, bead on a rotating rod held by a string or spring), or the limiting speed or angular speed set by a breaking tension or by friction.",
          "r2", "A bead on a SMOOTH rotating rod cannot stay on a circle (nothing pushes it inward); it must be held by a string, spring or friction.")])

rev("LOM-35", "Check that the student sees that friction alone supplies the centripetal force on a level road, so the safe speed is independent of mass.",
    ["level road, no skidding (static friction)"],
    "pbbs", "vctv")

rev("LOM-36", "Check that the student uses the normal force's horizontal component (and friction's, with signs) for banking.",
    ["mu_s tan(theta) < 1 for the largest safe speed (otherwise there is no upper limit)", "tan(theta) > mu_s if a non-zero least safe speed is asked (otherwise the car can stand still)",
     "theta at least 20 degrees when the sine-tangent error is used (they nearly coincide at small angles)", "mu here is mu_s"],
    "ppbs", "vvvv",
    fix=[("tested_knowledge", "Without friction the horizontal component of the normal force supplies the centripetal force: tan(theta) = v0^2/(r g). With static friction mu_s, v_max^2 = r g (tan(theta) + mu_s)/(1 - mu_s tan(theta)) (only if mu_s tan(theta) < 1; otherwise no upper limit) and v_min^2 = r g (tan(theta) - mu_s)/(1 + mu_s tan(theta)) (v_min = 0 if mu_s >= tan(theta)); friction acts down the slope above v0 and up the slope below v0; at v0 the normal force is mg/cos(theta), not mg cos(theta).",
          "astra", "Added the conditions under which v_max and v_min exist, the direction of friction above and below v0, and that the coefficient is the static one.")],
    mis_fix={1: ("Gets the friction signs wrong in the safe-speed formula.", "v_wrong = sqrt(r g (tan + mu)/(1 + mu tan)) or sqrt(r g (tan - mu)/(1 - mu tan))"),
             3: ("Unit slips: degrees taken as radians, or km/h not converted.", "slip, not a misconception: use sparingly and never as the main distractor")})

rev("LOM-37", "Check that the student resolves the tension of a conical pendulum and uses the cone's radius and height correctly.",
    ["cone angle between 15 and 75 degrees", "string taut"],
    "pbpp", "vvvv")

rev("LOM-38", "Check that the student writes the radial equation at the top and bottom of a vertical circle and over a hump, with the weight's correct sign.",
    ["for a string, v_top^2 >= g r (else the string goes slack)", "over a hump, v^2 < g r while the car stays in contact", "speeds at different heights linked by energy conservation (cross-chapter)"],
    "bbpb", "vvvv")
