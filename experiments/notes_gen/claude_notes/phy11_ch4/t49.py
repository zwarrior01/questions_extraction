from build import *

# ============================================================== 4.9 Common forces in mechanics
common = [
    P("cf-p1", r"Mechanics problems keep meeting the same few forces. Apart from gravity, every one of them is a **contact force**.",
      c=["contact-forces"]),
    T("cf-t1", ["Force", "Acts…", "Key facts"], [
        ["**Gravity** (weight $mg$)", "at a distance", "pervasive: every object on Earth has it; also governs planets; needs no medium"],
        ["**Normal reaction** $N$", "by contact", "the component of the contact force **perpendicular** to the surfaces in contact"],
        ["**Friction** $f$", "by contact", "the component of the contact force **parallel** to the surfaces; opposes relative motion"],
        [r"{{@fig-4-9/a:force|**Tension** $T$}}", "along a string or rope", "a pull along the string; the same throughout a massless string"],
        [r"{{@fig-4-9/b:force|**Spring force**}}", "by a stretched or compressed spring", r"$F = -kx$: proportional to the stretch, opposite to the displacement"],
        [r"{{@fig-4-9/c:force|**Viscous drag**}}, air resistance", "by a fluid on a moving body", "opposes motion through the fluid"],
        [r"{{@fig-4-9/d:force|**Buoyancy** (upthrust)}}", "by a fluid on an immersed body", "upward, equal to the weight of fluid displaced"],
    ], title="The common forces of mechanics", quick="Gravity acts at a distance; normal reaction, friction, tension, spring force, drag and buoyancy are contact forces.",
       c=["contact-forces"]),
    BF("phy11-04-fig-4-9", r"Contact forces, each shown with the weight: {{@fig-4-9/a:force|tension in a crane's rope}}, "
       r"{{@fig-4-9/b:force|the spring force}}, {{@fig-4-9/c:force|viscous drag on a stirred rod}} and {{@fig-4-9/d:force|the upthrust on an "
       r"immersed body}}.", c=["contact-forces"]),
    D("cf-d1", "Spring force (Hooke's law)", r"When a spring is stretched or compressed by $x$ (small), it pulls or pushes back with "
      r"$F = -kx$. $k$ is the **force constant** (spring constant); the minus sign means the force is opposite to the displacement from the "
      r"unstretched length, so it is a **restoring** force.", r"F = -kx", quick=r"$F = -kx$: restoring, proportional to the stretch $x$.",
      c=["spring"]),
    D("cf-d2", "Tension", r"The restoring force in a string, which is like a very stiff spring (huge $k$). For a string of **negligible mass** "
      r"the tension $T$ is the same all along it.", quick="Tension: pull along a string; same throughout a massless string.", c=["spring"]),
    TRAP("cf-tr1", r"Contact forces are **pairs** obeying the third law: the floor pushes the box up, and the box pushes the floor down equally. "
                   r"Decide carefully which of the pair acts on the body you are studying.", quick="Contact forces come in third-law pairs.",
         c=["contact-forces"]),
    CHK("cf-chk", [
        ("Which of these is not a contact force?", ["friction", "tension", "the gravitational force", "buoyancy"], 2, "Gravity acts at a distance."),
        ("A spring of force constant 200 N/m is stretched by 5 cm. The restoring force is:", ["10 N", "1000 N", "40 N", "4 N"], 0,
         r"$|F| = kx = 200 \times 0.05 = 10$ N, opposite to the stretch."),
    ]),
]

origin = [
    P("or-p1", r"Of the four fundamental forces, only **gravitational** and **electrical** forces matter in mechanics (the strong and weak "
               r"forces act inside nuclei). Surprisingly, all the contact forces, normal reaction, friction, tension, spring force, drag, "
               r"come from the **electrical** forces between the charged particles (nuclei and electrons) of the bodies in contact.",
      c=["microscopic"]),
    P("or-p2", r"The microscopic details are too complex to be useful for everyday mechanics, so each contact force is treated as its own "
               r"type, with properties found by experiment (like the laws of friction below).", c=["microscopic"]),
    CHK("or-chk", [
        ("Contact forces such as friction and the normal force arise fundamentally from:", ["gravitational forces", "electrical forces between charged constituents",
          "the strong nuclear force", "the weak nuclear force"], 1, "All contact forces trace back to electrical forces between atoms."),
        ("Which fundamental forces are relevant in mechanics?", ["strong and weak", "gravitational and electrical", "only gravitational", "only weak"], 1,
         "The others act only inside nuclei."),
    ]),
]

static = [
    P("sf-p1", r"A body rests on a table: gravity $mg$ is cancelled by the table's normal reaction $N$. Now push it gently: it does not move. If your push $F$ were the only horizontal force, the box would accelerate however "
               r"small $F$ was. So another force must appear and cancel it.", c=["static-friction"]),
    D("sf-d1", "Static friction", r"The force parallel to the surface that **opposes impending motion** (the motion that would happen if there "
      r"were no friction). It does not exist on its own: with no push, there is no static friction. As the push grows, "
      r"{{@fig-4-10/a:force-f-s|$f_s$}} grows with it, staying **equal and opposite** to {{@fig-4-10/a:force-f|the push $F$}}: it is "
      r"**self-adjusting**, up to a maximum.", quick=r"Static friction $f_s$ opposes impending motion; self-adjusting, $f_s = F$ until it reaches its limit.",
      c=["static-friction"]),
    BF("phy11-04-fig-4-10", r"(a) At rest: {{@fig-4-10/a:force-f-s|static friction $f_s$}} matches {{@fig-4-10/a:force-f|the push $F$}}, "
       r"{{@fig-4-10/a:net|net force zero}}. (b) Once sliding, {{@fig-4-10/b:force-f-k|kinetic friction $f_k$}}, usually smaller, opposes the motion.",
       c=["static-friction"]),
    BF("phy11-04-extra-friction-graph", r"Press Play: {{@extra-friction-graph/fb:force-f-s|static friction}} keeps pace with "
       r"{{@extra-friction-graph/fb:force-f|the push}} up to its maximum $\mu_s N$ ({{@extra-friction-graph:graph|the graph}}); then the block "
       r"slips and the smaller kinetic friction takes over.", c=["friction-graph"]),
    TRAP("sf-tr1", r"Static friction is **not** always $\mu_s N$. It is only as large as needed to prevent slipping. Use $f_s = \mu_s N$ only "
                   r"when you know the body is **just about to slip**.", quick=r"$f_s \le \mu_s N$; set $f_s = \mu_s N$ only at the point of slipping.",
         c=["static-friction"]),
    CHK("sf-chk", [
        (r"A 10 kg box ($\mu_s = 0.4$, $g = 10$ m/s$^2$) is pushed horizontally with 25 N. The friction on it is:", ["40 N", "25 N", "0", "30 N"], 1,
         r"Maximum static friction is $0.4 \times 100 = 40$ N; the push is only 25 N, so friction just balances it: 25 N."),
        ("When no force is applied to a box at rest on a floor, the static friction on it is:", [r"$\mu_s mg$", "$mg$", "zero", r"$\mu_k mg$"], 2,
         "Static friction appears only to oppose an impending motion."),
    ]),
]

laws = [
    FX("lw-fx1", "Law of static friction", r"f_s \le (f_s)_{\max} = \mu_s N",
       quick=r"$f_s \le \mu_s N$ (Eqs. 4.13, 4.14).",
       where=[[r"\mu_s", "coefficient of static friction: depends only on the pair of surfaces"], ["N", "normal force between the surfaces"]],
       note="The limiting friction does not depend on the area of contact.", c=["friction-laws"]),
    FX("lw-fx2", "Law of kinetic (sliding) friction", r"f_k = \mu_k N",
       quick=r"$f_k = \mu_k N$, with $\mu_k < \mu_s$ (Eq. 4.15).",
       where=[[r"\mu_k", "coefficient of kinetic friction"], ["N", "normal force"]],
       note="Kinetic friction is independent of the area of contact and nearly independent of the speed.", c=["friction-laws"]),
    T("lw-t1", ["", "Static friction", "Kinetic friction"], [
        ["Opposes", "**impending** relative motion", "**actual** relative motion"],
        ["Size", r"self-adjusting, from 0 up to $\mu_s N$", r"fixed, $\mu_k N$"],
        ["Coefficient", r"$\mu_s$ (larger)", r"$\mu_k$ (smaller): $\mu_k < \mu_s$"],
        ["Depends on area of contact?", "no", "no"],
        ["Depends on speed?", "—", "nearly independent"],
    ], title="Static versus kinetic friction", quick="Static: 0 to μs N, opposes impending motion; kinetic: μk N, opposes actual motion; μk < μs.",
       c=["friction-laws"]),
    P("lw-p1", r"Once sliding, the acceleration is $(F - f_k)/m$; at constant velocity $F = f_k$; with the push removed the body decelerates at "
               r"$f_k/m$ and stops. These laws are **empirical** and only approximate, unlike the fundamental laws of gravitation or "
               r"electricity, but they are very useful in practice.", c=["friction-laws"]),
    D("lw-d1", "Friction (general definition)", r"Friction is the component of the contact force **parallel** to the surfaces in contact that "
      r"opposes **relative** motion (impending or actual) between them. It opposes **relative** motion, not motion itself.",
      quick="Friction opposes relative motion between the surfaces, not motion as such.", c=["relative-motion"]),
    CHK("lw-chk", [
        ("For a given pair of surfaces:", [r"$\mu_k > \mu_s$", r"$\mu_k = \mu_s$", r"$\mu_k < \mu_s$", r"$\mu_k$ does not exist"], 2, "It is harder to start sliding than to keep sliding."),
        ("Doubling the area of contact (same normal force) makes the limiting friction:", ["double", "half", "unchanged", "four times"], 2,
         "Friction is independent of the area of contact."),
    ]),
]

train_box = [
    P("tb-p1", r"Friction can **cause** motion. A box lies on the floor of an accelerating train and stays still relative to the train, so it "
               r"is accelerating with the train. The only horizontal force on it is friction. Without friction the floor would slide away under "
               r"the box. Static friction opposes this **impending relative** motion and so drags the box **forward**, giving it the train's acceleration.",
      c=["friction-accelerates"]),
    EX("tb-ex1", r"**Example 4.7** Find the maximum acceleration of a train for which a box on its floor stays stationary relative to it, if "
                 r"$\mu_s = 0.15$ ($g = 10$ m s$^{-2}$).", [
        r"The box's acceleration comes only from static friction: $ma = f_s \le \mu_s N = \mu_s mg$.",
        r"So $a \le \mu_s g$, and $a_{\max} = 0.15 \times 10 = 1.5$ m s$^{-2}$, whatever the box's mass.",
    ], c=["friction-accelerates"]),
    L("tb-l1", [
        "You can **walk** only because static friction from the ground pushes your foot forward.",
        "A **car** accelerates because road friction on the tyres pushes it forward; on a very slippery road it cannot move.",
        "Even a living body needs an **external** force to accelerate: without friction we could not walk.",
    ], title="Friction that makes things move", quick="Walking, driving and the box in the train are all accelerated by static friction.",
       c=["friction-accelerates"]),
    CHK("tb-chk", [
        ("A box on the floor of an accelerating truck moves with it. The force accelerating the box is:", ["its weight", "the normal force",
          "static friction, forward", "kinetic friction, backward"], 2, "Friction opposes the impending backward slide, so it acts forward."),
        (r"With $\mu_s = 0.2$ ($g = 10$ m/s$^2$), the largest acceleration a truck can have without a crate on it sliding is:", [r"0.2 m/s$^2$", r"2 m/s$^2$", r"20 m/s$^2$", r"10 m/s$^2$"], 1,
         r"$a_{\max} = \mu_s g = 2$ m/s$^2$."),
    ]),
]

incline = [
    BF("phy11-04-fig-4-11", r"A block on a plane tilted to $15^\circ$, just about to slide: {{@fig-4-11:force-mg|its weight $mg$}} resolves into "
       r"{{@fig-4-11:components|$mg\sin\theta$ down the slope and $mg\cos\theta$ into it}}, balanced by {{@fig-4-11:force-f-s|static friction $f_s$}} "
       r"and {{@fig-4-11:force-n|the normal force $N$}}.", c=["incline"]),
    EX("ic-ex1", r"**Example 4.8** A 4 kg mass rests on a horizontal plane. The plane is gradually tilted until, at $\theta = 15^\circ$, the "
                 r"mass just begins to slide. Find $\mu_s$.", [
        r"Forces: {{@fig-4-11:force-mg|weight $mg$}} down, {{@fig-4-11:force-n|normal force $N$}} perpendicular to the plane, "
        r"{{@fig-4-11:force-f-s|static friction $f_s$}} up the slope.",
        r"Resolve {{@fig-4-11:components|the weight along and perpendicular to the plane}}: $mg\sin\theta = f_s$ and $mg\cos\theta = N$.",
        r"As $\theta$ grows, $f_s$ grows until, at $\theta_{\max}$, $f_s = \mu_s N$. Dividing: $\tan\theta_{\max} = \mu_s$.",
        r"$\mu_s = \tan 15^\circ \approx 0.27$. Note $\theta_{\max}$ depends only on $\mu_s$, not on the mass.",
    ], c=["incline"]),
    FX("ic-fx", "Slipping on a tilted plane", r"\tan\theta_{\max} = \mu_s", quick=r"A block starts to slip when $\tan\theta = \mu_s$, whatever its mass.",
       note=r"Below $\theta_{\max}$ the block stays at rest with $f_s = mg\sin\theta$ (less than $\mu_s N$).", c=["incline"]),
    BF("phy11-04-extra-incline-tilt", r"Play tilts the plane slowly: the block stays while {{@extra-incline-tilt/fb:components|$mg\sin\theta$}} is no "
       r"more than {{@extra-incline-tilt/fb:force-f-s|the largest static friction}} $\mu_s mg\cos\theta$, and slips once $\tan\theta > \mu_s$.",
       c=["incline"]),
    TRAP("ic-tr1", r"On an incline the normal force is $N = mg\cos\theta$, **not** $mg$. Friction limits must use this $N$.",
         quick=r"On an incline $N = mg\cos\theta$.", c=["incline"]),
    CHK("ic-chk", [
        (r"A block rests on a rough incline at angle $\theta$ below the slipping angle. The friction on it is:", [r"$\mu_s mg\cos\theta$", r"$mg\sin\theta$",
          r"$mg\cos\theta$", "zero"], 1, r"Static friction just balances the component $mg\sin\theta$."),
        (r"With $\mu_s = 0.75$, a block on a plane begins to slide when the angle reaches:", ["30°", "37°", "45°", "53°"], 1,
         r"$\tan\theta = 0.75$, so $\theta \approx 37^\circ$."),
    ]),
]

kinetic = [
    BF("phy11-04-fig-4-12", r"(a) {{@fig-4-12/a:trolley|A 20 kg trolley}} on a table ($\mu_k = 0.04$) pulled by {{@fig-4-12/a:hanging|a 3 kg block}} "
       r"over {{@fig-4-12/a:pulley|a pulley}}. (b) The block: {{@fig-4-12/b:force-t|$T$}} up, {{@fig-4-12/b:force-30-n|30 N}} down. "
       r"(c) The trolley: {{@fig-4-12/c:force-t|$T$}} forward, {{@fig-4-12/c:force-f-k|$f_k$}} backward.", c=["connected"]),
    EX("kf-ex1", r"**Example 4.9** Find the acceleration of the block-and-trolley system in Fig. 4.12(a) and the tension in the string, if "
                 r"$\mu_k = 0.04$ between trolley and table ($g = 10$ m s$^{-2}$, string massless).", [
        r"The string is inextensible and the pulley smooth, so {{@fig-4-12/a:hanging|the block}} and {{@fig-4-12/a:trolley|the trolley}} "
        r"have the same acceleration $a$, and the tension is the same at both ends.",
        r"Block ({{@fig-4-12/b:body|diagram (b)}}): {{@fig-4-12/b:force-30-n|weight 30 N}} down, {{@fig-4-12/b:force-t|$T$}} up: $30 - T = 3a$.",
        r"Trolley ({{@fig-4-12/c:body|diagram (c)}}): $N = 20 \times 10 = 200$ N, so {{@fig-4-12/c:force-f-k|$f_k$}} $= 0.04 \times 200 = 8$ N, "
        r"and $T - 8 = 20a$.",
        r"Add the two equations: $22 = 23a$, so $a = \dfrac{22}{23} \approx 0.96$ m s$^{-2}$; then $T = 30 - 3a \approx 27.1$ N.",
    ], c=["connected"]),
    TIP("kf-tip", r"Write one second-law equation **per body**, each with the forces on that body only, and link them by the shared "
                  r"acceleration and tension. Adding the equations makes the internal tension cancel."),
    CHK("kf-chk", [
        (r"A 5 kg block is pushed on a floor ($\mu_k = 0.2$, $g = 10$ m/s$^2$) by a 30 N horizontal force. Its acceleration is:", [r"2 m/s$^2$", r"4 m/s$^2$", r"6 m/s$^2$", r"5 m/s$^2$"], 1,
         r"$f_k = 0.2 \times 50 = 10$ N, net $20$ N, $a = 20/5 = 4$ m/s$^2$."),
        ("In Example 4.9, the tension is less than the hanging block's weight because:", ["the string stretches", "the block accelerates downward",
          "friction acts on the block", "the pulley has mass"], 1, r"For the block, $30 - T = 3a > 0$."),
    ]),
]

rolling = [
    P("rf-p1", r"A ring or sphere rolling **without slipping** touches the floor at one point, and that point is momentarily at rest relative "
               r"to the floor. Ideally, then, there is no static or kinetic friction and it would roll forever.", c=["rolling"]),
    D("rf-d1", "Rolling friction", r"In practice a rolling body does slow down. The surfaces deform slightly, so contact is over a small area, "
      r"not a point, and the parallel part of the contact force opposes the motion. For the same weight, rolling friction is **much smaller** "
      r"(2 or 3 orders of magnitude) than static or sliding friction.", quick="Rolling friction: from slight deformation; 100–1000 times smaller than sliding friction.",
      c=["rolling"]),
    P("rf-p2", r"That is why the invention of the **wheel** was a milestone in human history.", c=["rolling"]),
    CHK("rf-chk", [
        ("Rolling friction arises mainly because:", ["the contact point slides", "the surfaces deform slightly, giving a finite contact area",
          "air resistance acts", "the body is heavy"], 1, "Ideal rolling has a stationary contact point; real surfaces deform."),
        ("Compared with sliding friction for the same weight, rolling friction is:", ["much larger", "about equal", "much smaller", "zero"], 2,
         "Smaller by 2 or 3 orders of magnitude."),
    ]),
]

uses = [
    T("us-t1", ["Friction is a problem…", "Friction is essential…"], [
        ["in machines: it opposes relative motion of parts and wastes power as heat", "for walking: static friction pushes the foot forward"],
        ["it causes wear and tear", "for brakes: kinetic friction stops vehicles and machines"],
        ["", "for a car to start, stop or turn on a road"],
    ], title="Friction: enemy and friend", quick="Unwanted in machines (heat, wear); essential for walking, brakes and driving.", c=["friction-uses"]),
    BF("phy11-04-fig-4-13", r"Two ways of reducing friction: (a) {{@fig-4-13/a:balls|ball bearings}} between {{@fig-4-13/a:shaft|a shaft}} and "
       r"{{@fig-4-13/a:outer|its housing}} replace sliding by rolling; (b) {{@fig-4-13/b:air|a cushion of compressed air}} from "
       r"{{@fig-4-13/b:balloon|a balloon}} lifts {{@fig-4-13/b:disc|a disc}} off the surface.", c=["friction-uses"]),
    L("us-l1", [
        "**Lubricants** (oil, grease) reduce kinetic friction between moving parts.",
        r"**Ball bearings** ({{@fig-4-13/a:balls|Fig. 4.13(a)}}): rolling friction is far smaller than sliding friction.",
        r"**An air cushion** ({{@fig-4-13/b:air|Fig. 4.13(b)}}) between surfaces in relative motion.",
    ], title="Ways to reduce friction", quick="Lubricants, ball bearings, air cushions.", c=["friction-uses"]),
    CHK("us-chk", [
        ("Ball bearings reduce friction because:", ["they are smooth", "rolling friction is much less than sliding friction", "they are made of steel", "they remove the normal force"], 1,
         "They convert sliding into rolling."),
        ("Which situation depends on friction being present?", ["a satellite in orbit", "a person walking", "a hockey puck on ideal ice", "a ball in free fall"], 1,
         "Static friction pushes the foot forward."),
    ]),
]

concepts_49 = {
    "contact-forces": con("cf-t1", "Common forces", "Gravity at a distance; the rest are contact forces."),
    "spring": con("cf-d1", "Spring force", "F = −kx, restoring."),
    "microscopic": con("or-p1", "Origin of contact forces", "Electrical forces between atoms."),
    "static-friction": con("sf-d1", "Static friction", "Self-adjusting, opposes impending motion, up to μs N."),
    "friction-graph": con("sf-tr1", "When f_s = μs N", "Only at the point of slipping."),
    "friction-laws": con("lw-t1", "Laws of friction", "fs ≤ μs N; fk = μk N; μk < μs; area-independent."),
    "relative-motion": con("lw-d1", "Relative motion", "Friction opposes relative motion, not motion."),
    "friction-accelerates": con("tb-p1", "Friction can accelerate", "Box in a train, walking, cars."),
    "incline": con("ic-fx", "Inclined plane", "Slips when tan θ = μs."),
    "connected": con("kf-ex1", "Connected bodies", "One equation per body; shared a and T."),
    "rolling": con("rf-d1", "Rolling friction", "Much smaller than sliding friction."),
    "friction-uses": con("us-t1", "Uses of friction", "Unwanted in machines; needed to walk, brake, drive."),
}

NOTE_49 = note("4.9", "8790b71b-7c3d-4bc9-b83c-7ce15269a6b7", "Common forces in mechanics", [
    sub("common-forces", "f12a706b-38ee-4f40-af5c-4b2edbc49287", "Common forces in mechanics", common),
    sub("microscopic-origin", "ce2f424e-3689-4423-b6c7-833df121bc5b", "Microscopic origin of contact forces", origin),
    sub("static-friction", "01881865-c4db-4f5c-9ea2-751693b7f5b0", "Static friction", static),
    sub("friction-laws", "cc6c7d62-2c97-465c-9a84-a601643c9449", "Laws of static and kinetic friction", laws),
    sub("friction-accelerates", "cbf1af3f-5066-4839-8107-fbb8c7175ef0", "Static friction providing acceleration", train_box),
    sub("incline", "4a1a84ac-9b55-4ce2-8972-9f3e1c638868", "Friction on an inclined plane", incline),
    sub("kinetic-application", "50373c49-076b-4990-8df8-307d3141cbf9", "Kinetic friction: a connected system", kinetic),
    sub("rolling", "c9af3744-17ae-4c5a-b585-9d0dc730f63f", "Rolling friction", rolling),
    sub("friction-uses", "5f5b8df3-1151-4db9-943f-a6b5592458d3", "Reducing friction, and why it is needed", uses),
], concepts_49, [
    "Gravity acts at a distance; normal reaction, friction, tension, spring force, drag and buoyancy are contact forces.",
    "Contact forces come from electrical forces between atoms.",
    r"Spring force $F = -kx$; tension is the same throughout a massless string.",
    r"Static friction is self-adjusting: $f_s \le \mu_s N$; kinetic friction $f_k = \mu_k N$, with $\mu_k < \mu_s$.",
    "Friction is independent of the area of contact and opposes relative motion.",
    r"Box in a train: $a_{\max} = \mu_s g$. Incline: slips when $\tan\theta = \mu_s$.",
    "Rolling friction is far smaller than sliding friction; lubricants, bearings and air cushions reduce friction.",
])
