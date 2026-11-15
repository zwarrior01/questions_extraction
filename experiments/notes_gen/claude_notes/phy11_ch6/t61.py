"""6.1 Introduction: particles, rigid bodies and their possible motions."""
from build import *

TOPIC = {"id": "6617c0bd-317e-4c30-ab41-2d190f035a8d", "number": "6.1", "name": "Introduction"}
RIGID = ("rigid-bodies-and-extended-systems", "a65fc849-0d86-41c7-922a-309ca8580e13", "Rigid Bodies and Extended Systems")
MOTION = ("6-1-1-what-kind-of-motion-can-a-rigid-bo", "c8164171-85f5-49a7-96ee-a976c69607fa",
          "6.1.1 What kind of motion can a rigid body have?")

rigid = [
    P("rigid-p1", r"A cylinder of radius $0.20\ \mathrm m$ slides down a slope. Mark two opposite points $P$ and $Q$ on its rim, $0.40\ \mathrm m$ apart. "
      r"**Predict first:** if the cylinder turns while it moves, can a single moving dot tell you which way the marks face? A dot can track one "
      r"location, but has no size to show which way the cylinder faces. A real cylinder has size and many parts."),
    D("rigid-particle", "Particle", r"A particle is ideally represented as a point mass having no size. An ideal model is a simplified description used to study an object.", quick="A particle is an ideal point mass with no size.", c=["rigid-bodies-and-extended-systems-particle"]),
    P("rigid-p2", r"Earlier motion results treated a single particle and were also applied to bodies of finite size when their motion could be "
      r"represented by a particle. An **extended body** has finite size, meaning its size is not zero; it is a system of particles, meaning parts chosen together for study. "
      r"The point model is often inadequate when the parts' motion or the body's orientation (which way a line fixed in it points) matters. "
      r"The centre of mass is a useful point for describing the system's motion as a whole; its definition comes in the next section."),
    D("rigid-def", "Rigid body", r"Ideally a rigid body is a body with a perfectly definite and unchanging shape. The distances between all pairs of particles of such a body do not change.",
      latex=r"d_{ij}(t)=d_{ij}(0)", quick="In a rigid body every pair of particles stays the same distance apart.", c=["rigid-bodies-and-extended-systems-rigid"]),
    FX("rigid-f1", "Fixed separation in a rigid body", r"d_{ij}(t)=d_{ij}(0)", r"Every pair separation stays fixed as the body moves.",
       where=[(r"d_{ij}", "distance between particles i and j"), (r"t", "time"), (r"0", "the starting instant")],
       note=r"Distance unit: metre (m); dimensions $[L]$. Time unit: second (s); dimensions $[T]$. Fixed separation allows the body to move and turn.",
       c=["rigid-bodies-and-extended-systems-rigid"]),
    P("rigid-numbers", r"Their separation stays $d_{PQ}=2R=2(0.20)=0.40\ \mathrm m$ as the cylinder moves or turns. This fixed diameter is between "
      r"two points fixed in the body; during rolling, the material point that touches the slope changes."),
    L("rigid-use", [r"No real body is perfectly rigid: a force can deform it, or change its shape.",
                     r"When deformation is negligible (small enough to ignore for the question), ignore warping (twisting out of shape), bending and vibration.",
                     r"Wheels, tops, steel beams, molecules and planets can be treated as rigid in situations where those shape changes do not matter."],
      title="When the rigid-body model helps", c=["rigid-bodies-and-extended-systems-rigid"]),
    CORE(TRAP("rigid-tr1", r"**Wrong:** the $0.40\ \mathrm m$ separation stays fixed, so neither mark can move. **Fix:** fixed separation does not mean fixed position; both marks can move together or turn.",
              r"Rigid means fixed separations, not fixed positions.", c=["rigid-bodies-and-extended-systems-rigid"])),
    TIP("rigid-tip", r"Choose the system; ask whether its size or orientation matters; decide whether deformation is small enough to ignore; then track the relevant points. Check that every pair separation is preserved."),
    CHK("rigid-check", [
        (r"A cylinder moves while two opposite rim marks remain $0.40\ \mathrm m$ apart. What follows?",
         [r"Neither mark moves.", r"The marks may move while their separation stays fixed.", r"The cylinder must be a point particle.", r"Their velocities must always differ."], 1,
         r"Fixed separation does not fix either position. A point model loses the body's finite size, and in pure translation the marks can have equal velocities."),
        (r"A steel beam bends noticeably under a load. Which model best captures that bending?",
         [r"An ideal rigid beam", r"A point mass alone", r"An extended body allowed to deform", r"A rigid body with all points fixed"], 2,
         r"Bending changes distances within the beam, so the model must allow deformation; a point has no shape to bend. A rigid body with every point fixed also cannot bend; fixing every point is unnecessary."),
    ], explain=(r"Why do we use both particle and rigid-body models for real objects?",
                [r"A particle is a size-free point mass.", r"Finite size and orientation can matter for an extended body, which is a system of particles.",
                 r"A rigid body keeps all pair distances fixed.", r"Real deformation may be small enough to ignore."]),
       c=["rigid-bodies-and-extended-systems-particle", "rigid-bodies-and-extended-systems-rigid"]),
]

# One cylinder story throughout: R = 0.20 m and the centre moves down the slope at 2.0 m/s.
fig66 = {"tool": "panels", "fig_id": "phy11-06-fig-6-6", "params": {"columns": 1, "sequence": True, "panels": [
    {"tool": "rigid_motion", "params": {"mode": "path"}, "caption": "pure translation"},
    {"tool": "rigid_motion", "params": {"mode": "path", "rotate": True}, "caption": "translation + rotation"}]}}

FADED_SLIDE = {"type": "faded", "label": "Your turn: sliding cylinder", "data": {
    "title": "The same cylinder, sliding without turning",
    "problem": r"The same cylinder slides without turning with its centre at $2.0\ \mathrm{m\,s^{-1}}$ down the incline. Find the top and bottom velocities.",
    "steps": [
        {"show": r"Pure translation: all points have the same velocity at an instant.", "say": "Use the instantaneous pure-translation rule."},
        {"show": r"$v_P=v_Q=v_O=2.0\ \mathrm{m\,s^{-1}}$ down the slope", "say": "All points share the centre's velocity.",
         "ask": {"prompt": r"The top and bottom speeds, in $\mathrm{m\,s^{-1}}$, are:", "choices": ["$4.0$ and $0$", "$2.0$ and $2.0$", "$0$ and $0$", "$2.0$ and $0$"], "answer": 1,
                  "why": ["Those are the rolling values.", "", "The centre is moving, so all points cannot be at rest.", "This incorrectly imposes no-slip contact on a sliding cylinder."]}}
    ], "result": r"Both are $2.0\ \mathrm{m\,s^{-1}}$ down the slope."}}

motion = [
    P("motion-intro", r"A cylinder of radius $0.20\ \mathrm m$ moves down a slope. Mark its centre $O$, its top point $P$ and the point $Q$ touching the slope. "
      r"Velocity tells us both speed and direction. At one instant $O$ moves down the slope at $2.0\ \mathrm{m\,s^{-1}}$. Predict first: if the cylinder slides without turning or rolls without slipping, "
      r"do $P$ and $Q$ have the same velocity as $O$ in both cases? Instantaneous means at one chosen instant. Rolling without slipping means the point touching the slope "
      r"is at rest relative to the slope at that instant."),
    CONTRAST("motion-ct1", "Same centre path, two motions", None,
      [{"title": "A: slides without turning", "tone": "blue", "facts": [
          ["orientation", "no turn"], ["instantaneous velocities", r"$\vec v_O=\vec v_P=\vec v_Q=2.0\ \mathrm{m\,s^{-1}}$ down the slope"]]},
       {"title": "B: rolls without slipping", "tone": "amber", "facts": [
          ["orientation", "turns while translating"], ["instantaneous speeds", r"$v_O=2.0$, $v_P=4.0$, $v_Q=0\ \mathrm{m\,s^{-1}}$"]]}],
      r"A shared path for one point does not tell us whether the body also turns. The pictures show a different body on a curved path; the cylinder speeds in the cards are for our slope example.",
      c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-translation", "6-1-1-what-kind-of-motion-can-a-rigid-bo-combined"]),
    F("phy11-06-fig-6-6", "panels", {"columns": 1, "sequence": True, "panels": [
        {"tool": "rigid_motion", "params": {"mode": "path"}, "caption": "pure translation"},
        {"tool": "rigid_motion", "params": {"mode": "path", "rotate": True}, "caption": "translation + rotation"}]},
      "Compare the path of the centre in pure translation and in translation plus rotation.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-translation", "6-1-1-what-kind-of-motion-can-a-rigid-bo-combined"]),
    D("motion-def", "Pure translational motion", r"In pure translational motion at any instant of time, all particles of the body have the same velocity.",
      latex=r"\vec v_i(t)=\vec v_j(t)", quick=r"At any instant, every particle in pure translation has the same velocity.",
      c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-translation"]),
    FX("motion-f1", "Instantaneous velocity in pure translation", r"\vec v_i(t)=\vec v_j(t)", r"All points have the same velocity at a chosen instant.",
       where=[(r"\vec v_i,\vec v_j", "velocities of any two body points i and j"), (r"t", "time")],
       note=r"Velocity unit: $\mathrm{m\,s^{-1}}$; dimensions $[LT^{-1}]$. Velocity includes direction as well as speed. The shared velocity may change with time.",
       c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-translation"]),
    P("motion-slide", r"A rectangular {{phy11-06-fig-6-1.body|rigid block}} slides down an {{phy11-06-fig-6-1.incline|inclined plane}}, a sloping surface, without sideways movement or turning. Its {{phy11-06-fig-6-1.points|points $P_1$ and $P_2$}} have equal {{phy11-06-fig-6-1.velocities|velocity arrows}} at each instant, though they can speed up together."),
    F("phy11-06-fig-6-1", "rigid_motion", {"mode": "slide", "theta": 28}, "Play: compare both arrows at the same instant.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-translation"]),
    P("motion-path", r"$O$ is the centre of mass and $P$ any body point. Their positions at three instants are $O_1,O_2,O_3$ and $P_1,P_2,P_3$. "
      r"The {{phy11-06-fig-6-6-a.path|path of $O$}}, $Tr_1$ or $Tr_2$, is the translational trajectory (the path followed). In {{phy11-06-fig-6-6-a.body|pure translation}}, $\vec v_O=\vec v_P$ and the orientation of $OP$ stays fixed: $\alpha_1=\alpha_2=\alpha_3$, each angle measured from a fixed horizontal direction. With {{phy11-06-fig-6-6-b.body|translation plus rotation}}, the {{phy11-06-fig-6-6-b.path|same path of $O$}} is possible, but velocities differ and the three angles may differ. $\alpha$ is an orientation angle, measured in radians or degrees, and is dimensionless. Try reproducing both motions with a heavy book moving along the same path."),
    P("motion-roll", r"A solid wooden or metallic {{phy11-06-fig-6-2.body|cylinder}} rolls down the {{phy11-06-fig-6-2.incline|same incline}} and turns. At the depicted instant its {{phy11-06-fig-6-2.points|points $P_1,P_2,P_3,P_4$}} have different {{phy11-06-fig-6-2.velocities|velocities}}. $P_3$ is the contact point and is instantaneously at rest if rolling without slipping. Therefore rolling is not pure translation. A different material point reaches contact as the cylinder rolls."),
    F("phy11-06-fig-6-2", "rigid_motion", {"mode": "roll", "theta": 28}, "Play: a different material point reaches contact as the cylinder rolls; the current contact point is instantaneously at rest.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-combined"]),
    P("motion-add", r"At any point, add the centre's velocity to the velocity due to turning about the centre: $\vec v_X=\vec v_O+\vec v_{X/O}$. Here $X$ is a body point, $O$ the centre, and $\vec v_{X/O}$ its turning velocity relative to the centre. Each term is a velocity in $\mathrm{m\,s^{-1}}$, with dimensions $[LT^{-1}]$. On the {{phy11-06-extra-rolling-velocities.incline|incline}}, the {{phy11-06-extra-rolling-velocities.body|cylinder}} has {{phy11-06-extra-rolling-velocities.points|marked points}}. At each, add the {{phy11-06-extra-rolling-velocities.parts|centre and turning velocity components}} to get the {{phy11-06-extra-rolling-velocities.velocities|resultant velocity}}. At the top of the cylinder, the turning part points down the slope; at contact it points up. For rolling without slipping, their rim magnitudes equal the centre speed."),
    F("phy11-06-extra-rolling-velocities", "rigid_motion", {"mode": "roll", "theta": 28, "decompose": True},
      "Grey: centre velocity; amber: turning velocity; blue: resultant. At the current contact point the two parts cancel.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-combined"]),
    CARDS("motion-cards", "The same cylinder at the same instant", [
        {"title": "Top P", "tone": "blue", "latex": [r"v_O=+2.0\ \mathrm{m\,s^{-1}}", r"v_{P/O}=+2.0\ \mathrm{m\,s^{-1}}", r"v_P=2.0+2.0=+4.0\ \mathrm{m\,s^{-1}}"], "result": r"$+4.0\ \mathrm{m\,s^{-1}}$ down the slope"},
        {"title": "Contact Q", "tone": "amber", "latex": [r"v_O=+2.0\ \mathrm{m\,s^{-1}}", r"v_{Q/O}=-2.0\ \mathrm{m\,s^{-1}}", r"v_Q=2.0-2.0=0\ \mathrm{m\,s^{-1}}"], "result": r"$0\ \mathrm{m\,s^{-1}}$"}],
      caption=r"Take down the slope as positive. At the centre the relative turning term is zero, so $v_O=2.0\ \mathrm{m\,s^{-1}}$.",
      c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-combined"]),
    D("motion-axis-def", "Axis of rotation", r"The line or fixed axis about which the body is rotating is its axis of rotation.",
      quick="The axis of rotation is the line about which a body turns.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-rotation"]),
    P("motion-axis", r"Fixing a body along a straight line prevents translation and permits rotation about that line. In rotation about a fixed axis, every particle moves in a circle in a plane perpendicular to the axis (at right angles to it), with its centre on the axis. Points on the axis have radius zero and stay stationary."),
    P("motion-fan", r"A {{phy11-06-fig-6-3-a.body|ceiling fan}} turns about its {{phy11-06-fig-6-3-a.axis|fixed axis}}; a {{phy11-06-fig-6-3-b.body|potter's wheel}} turns about its {{phy11-06-fig-6-3-b.axis|fixed axis}}. Giant wheels and merry-go-rounds are other examples."),
    F("phy11-06-fig-6-3", "panels", {"columns": 2, "panels": [
        {"tool": "rotating_objects", "params": {"kind": "ceiling_fan"}, "caption": "ceiling fan"},
        {"tool": "rotating_objects", "params": {"kind": "potter_wheel"}, "caption": "potter's wheel"}]},
      "Play: watch the fixed axes and turning bodies.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-rotation"]),
    P("motion-circles", r"A {{phy11-06-fig-6-4.body|rigid body}} turns around the fixed $z$-axis among the {{phy11-06-fig-6-4.axes|reference axes}}. {{phy11-06-fig-6-4.points|$P_1$ and $P_2$}} trace {{phy11-06-fig-6-4.circles|circles}} centred at $C_1,C_2$ on the axis, with radii $r_1,r_2$ equal to their perpendicular distances from it. The circles may lie in different planes, both perpendicular to the axis. $P_3$ lies on the axis, so $r=0$ and it stays still. Hold our cylinder on its fixed centre line and turn it. A point on that line stays still; a rim point traces a circle of radius $R=0.20\ \mathrm m$. Its full path is $C=2\pi R=0.40\pi\ \mathrm m\approx1.26\ \mathrm m$. Each point stays the same distance from the axis and at the same position along it, so its path is a circle in a plane perpendicular to the axis. Radius $r$ and circumference $C$ are lengths in metres, dimensions $[L]."),
    F("phy11-06-fig-6-4", "axis_rotation", {"mode": "circles"}, "Play: compare the two circular paths and the point on the axis.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-rotation"]),
    D("motion-precession-def", "Precession", r"The movement of a spinning top's axis around the vertical through its fixed point of contact is called precession.",
      quick="Precession is the movement of a spinning top's axis around the vertical through its fixed tip.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-fixed-point"]),
    P("motion-fixed-point", r"A {{phy11-06-fig-6-5-a.body|spinning top}} that does not slip has a fixed contact point $O$. Its axis passes through $O$ but moves around the vertical, sweeping a cone. An {{phy11-06-fig-6-5-b.body|oscillating table fan}} swings back and forth about a fixed pivot $O$, a point about which it can turn, while its blades rotate and their {{phy11-06-fig-6-5-b.axis|rotation axis}} swings sideways in a horizontal plane about the vertical through the pivot. A pedestal fan can do the same. In each case one point is fixed, but the rotation axis moves through it. Unless stated otherwise, this chapter studies rotation about a fixed axis."),
    F("phy11-06-fig-6-5", "panels", {"columns": 2, "panels": [
        {"tool": "rotating_objects", "params": {"kind": "top"}, "caption": "spinning top"},
        {"tool": "rotating_objects", "params": {"kind": "table_fan"}, "caption": "oscillating table fan"}]},
      "Play: compare the fixed point with the moving axis.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-fixed-point"]),
    L("motion-summary", [r"A body that is not fixed or pivoted can translate without turning, or combine translation with rotation.",
                          r"A fixed or pivoted body can rotate about an axis that stays fixed or moves through a fixed point.",
                          r"Rolling down the incline combines translation with turning about the cylinder's own axis. That axis moves with the cylinder; it is fixed relative to the cylinder, not to the ground."],
      title="Decide which motion is possible", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-translation", "6-1-1-what-kind-of-motion-can-a-rigid-bo-rotation", "6-1-1-what-kind-of-motion-can-a-rigid-bo-combined"]),
    CORE(TRAP("motion-tr1", r"**Wrong:** equal speeds prove pure translation. **Fix:** all particle velocities must have the same direction as well as the same speed at the same instant.", r"Pure translation means identical velocity vectors, not just equal speeds.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-translation"])),
    CORE(TRAP("motion-tr2", r"**Wrong:** the rolling cylinder's contact particle stays at rest for the whole trip. **Fix:** the particle at contact is instantaneously at rest; a different material point reaches contact later.", r"Only the current contact point is instantaneously at rest.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-combined"])),
    CORE(TRAP("motion-tr3", r"**Wrong:** a fixed point means a fixed rotation axis. **Fix:** a top's axis moves around while its tip stays fixed.", r"A fixed point does not require a fixed axis.", c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-fixed-point"])),
    SEE(EX("motion-ex1", r"A cylinder of radius $0.20\ \mathrm m$ rolls without slipping down a slope. Its centre moves at $2.0\ \mathrm{m\,s^{-1}}$. Find the velocities of the centre, top and contact point relative to the ground.", [
        r"**Which rule?** Add the centre velocity and the turning velocity relative to the centre.",
        r"Take down the slope as positive; $v_O=+2.0\ \mathrm{m\,s^{-1}}$.",
        r"No slipping makes the rim's turning speed $2.0\ \mathrm{m\,s^{-1}}$: at the top it is $+2.0$ relative to the centre, and at contact it is $-2.0$.",
        r"$v_P=+2.0+2.0=+4.0\ \mathrm{m\,s^{-1}}$; $v_Q=+2.0-2.0=0$; $v_O=+2.0\ \mathrm{m\,s^{-1}}$.",
        r"Check: all are velocities. The contact is instantaneously at rest, and the different velocities show this is not pure translation."], c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-combined"]), FADED_SLIDE),
    CORE(TIP("motion-tip", r"Choose a reference frame, the viewpoint relative to which you measure motion, and an instant. Compare the full velocity vectors of two points. If they agree for every point, motion is pure translation. For turning, identify the axis and ask which points lie on it. For rolling, add centre and turning velocities and check the instantaneous contact.")),
    CHK("motion-check", [
        (r"At one instant the centre of a cylinder rolling without slipping moves down a slope at $2.0\ \mathrm{m\,s^{-1}}$. Which pair gives the velocities of its top and contact points relative to the slope? All speeds are in $\mathrm{m\,s^{-1}}$.",
         [r"$2.0$ down and $2.0$ down", r"$0$ and $4.0$ down", r"$4.0$ down and $0", r"$4.0$ down and $2.0$ up"], 2,
         r"The turning velocity adds at the top and cancels the centre velocity at contact. The first choice treats rolling as pure translation; the second swaps the top and contact results; the fourth uses the contact point's velocity relative to the centre as its velocity relative to the slope."),
        (r"A rigid body rotates about a fixed line. Which is necessarily true?",
         [r"Every point has the same velocity.", r"Every point on the line remains stationary.", r"Every point travels in the same circle.", r"Its axis must sweep out a cone."], 1,
         r"Points on the fixed axis have zero distance from it and remain stationary. Other points trace circles of different radii, while a conical moving axis describes precession, not fixed-axis rotation. Equal velocities at every point describe pure translation, not a body that is turning."),
    ], explain=(r"How can a body follow the same centre-of-mass path in pure translation and in translation plus rotation?",
                [r"$O$ follows the same path in both.", r"In pure translation all instantaneous velocities agree and $OP$ keeps its orientation.",
                 r"With added rotation, $OP$ can change direction and particle velocities can differ.", r"Rolling is an example of translation plus rotation."]),
       c=["6-1-1-what-kind-of-motion-can-a-rigid-bo-translation", "6-1-1-what-kind-of-motion-can-a-rigid-bo-rotation", "6-1-1-what-kind-of-motion-can-a-rigid-bo-combined"]),
]

CONCEPTS = {
    "rigid-bodies-and-extended-systems-particle": con("rigid-particle", "Particle and extended body", "Use a point model only when size and orientation do not matter."),
    "rigid-bodies-and-extended-systems-rigid": con("rigid-def", "Rigid body", "Rigid means every pair separation stays fixed, not every position."),
    "6-1-1-what-kind-of-motion-can-a-rigid-bo-translation": con("motion-def", "Pure translation", "At each instant all particles share the same velocity vector."),
    "6-1-1-what-kind-of-motion-can-a-rigid-bo-rotation": con("motion-axis-def", "Fixed-axis rotation", "Points on the fixed axis remain stationary; other points trace circles."),
    "6-1-1-what-kind-of-motion-can-a-rigid-bo-combined": con("motion-add", "Translation with rotation", "Point velocity is the centre velocity plus its velocity relative to the centre."),
    "6-1-1-what-kind-of-motion-can-a-rigid-bo-fixed-point": con("motion-precession-def", "Fixed point with a moving axis", "A fixed point does not mean the rotation axis is fixed."),
}

RECAP = [
    r"A particle is a point mass with no size; an extended body has finite size and is a system of particles.",
    r"An ideal rigid body keeps every pair distance fixed. Real bodies deform, but negligible deformation may be ignored.",
    r"In pure translation, every particle has the same velocity at an instant; velocity includes direction.",
    r"Rolling combines translation and rotation; without slipping the current contact point is instantaneously at rest.",
    r"About a fixed axis, points move in perpendicular circles centred on the axis; points on it remain still.",
    r"A top or oscillating fan can rotate about an axis that moves through a fixed point; this chapter focuses on fixed axes.",
]

NOTE = note("6.1", TOPIC["id"], TOPIC["name"], [sub(*RIGID, rigid), sub(*MOTION, motion)], CONCEPTS, RECAP)
NOTE["author"] = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
