from build import *

# ============================================================== 3.9 Projectile motion
pintro = [
    D("pj-d1", "Projectile", r"An object that is **in flight after being thrown or projected** and then moves under gravity alone: a "
      r"football, a cricket ball, a stone. Its path is called its **trajectory**. We assume ==air resistance is negligible==.",
      quick="Projectile: thrown, then moving under gravity alone (air resistance neglected).", c=["projectile"]),
    P("pj-p1", r"The whole of projectile motion follows from Section 3.8: once in flight, the only acceleration is gravity, which is "
               r"**constant** and **vertically downward**. Galileo was the first to state that the horizontal and vertical motions are "
               r"**independent** of each other, in his *Dialogue on the great world systems* (1632). Choosing perpendicular axes, "
               r"$x$ horizontal and $y$ vertical, is what makes the analysis simple: one component of the velocity stays constant and "
               r"only the other changes.", c=["projectile"]),
    T("pj-t1", ["", "Horizontal ($x$)", "Vertical ($y$, up positive)"], [
        ["Acceleration", r"$a_x = 0$", r"$a_y = -g$"],
        [r"{{@fig-3-16:launch|Initial velocity}}", r"{{@fig-3-16:components|$v_{0x} = v_0\cos\theta_0$}}", r"{{@fig-3-16:components|$v_{0y} = v_0\sin\theta_0$}}"],
        [r"{{@fig-3-17:velocities|Velocity at time $t$}}", r"$v_x = v_0\cos\theta_0$ (**never changes**)", r"$v_y = v_0\sin\theta_0 - gt$"],
        ["Position at time $t$", r"$x = (v_0\cos\theta_0)\,t$", r"$y = (v_0\sin\theta_0)\,t - \tfrac{1}{2}gt^2$"],
        ["Like", "uniform motion along a line", "a ball thrown straight up (Chapter 2)"],
    ], title=r"A projectile = uniform motion across + free fall up and down (launched from the origin at angle $\theta_0$)",
       quick=r"$x = (v_0\cos\theta_0)t$, $y = (v_0\sin\theta_0)t - \tfrac{1}{2}gt^2$; $v_x$ constant, $v_y = v_0\sin\theta_0 - gt$.",
       c=["projectile-equations"]),
    BF("phy11-03-fig-3-16", r"{{@fig-3-16:launch|The launch velocity $\mathbf{v_0}$}} at angle $\theta_0$ splits into "
       r"{{@fig-3-16:components|$v_0\cos\theta_0$ (horizontal, unchanged for the whole flight) and $v_0\sin\theta_0$ (vertical, reduced by gravity)}}.", c=["projectile-equations"]),
    BF("phy11-03-fig-3-17", r"{{@fig-3-17:velocities|The velocity and its components}} at several points of {{@fig-3-17:path|the path}}: $v_x$ is the same everywhere; $v_y$ shrinks to zero at the top, "
       r"then grows downward. Press Play to fly it.", c=["projectile-equations"]),
    L("pj-l1", [
        r"**At the highest point** $v_y = 0$: {{@fig-3-17:velocities|the velocity is horizontal}}, equal to $v_0\cos\theta_0$. This is the **minimum speed** (not zero, unless thrown straight up).",
        r"**The acceleration is $g$ downward at every point**, including the top. At the top, $\mathbf{v}$ and $\mathbf{a}$ are perpendicular.",
        r"**Symmetry:** at equal heights on the way up and down {{@fig-3-17:path|the path}} the speed is the same; $v_x$ is unchanged and $v_y$ just reverses sign.",
        r"**Landing at the launch level** the velocity is $v_0\cos\theta_0\,\hat{i} - v_0\sin\theta_0\,\hat{j}$: same speed, angle $\theta_0$ below the horizontal.",
    ], title="What the components tell you", quick=r"Top: $v = v_0\cos\theta_0$ (minimum), $a = g$ down; symmetric up and down.", c=["projectile-features"]),
    TIP("pj-tip", r"The vertical motion is exactly Chapter 2's free fall, so its third equation works too: at height $y$, "
                  r"$v_y^2 = (v_0\sin\theta_0)^2 - 2gy$. It gives the vertical speed at any height without finding the time first."),
    TRAP("pj-tr1", r"\"At the highest point the velocity and acceleration are both zero\" is wrong twice: the velocity is $v_0\cos\theta_0$ "
                   r"(horizontal) and the acceleration is still $g$ downward.", quick=r"Top: $v = v_0\cos\theta_0 \ne 0$, $a = g$ downward.",
         c=["projectile-features"]),
    CHK("pj-chk", [
        ("During a projectile's flight (no air resistance), which quantity stays constant?", ["speed", "vertical velocity", "horizontal velocity", "height"], 2,
         r"$a_x = 0$, so $v_x = v_0\cos\theta_0$ throughout."),
        ("The speed of a projectile is least:", ["at launch", "at the highest point", "just before landing", "halfway up"], 1,
         r"There $v_y = 0$ and only $v_0\cos\theta_0$ remains."),
        ("The speed of a projectile at its highest point is half its launch speed. The launch angle is:", ["30°", "45°", "60°", "75°"], 2,
         r"$v_0\cos\theta_0 = v_0/2$, so $\cos\theta_0 = 1/2$."),
    ], explain=("Explain why a projectile's horizontal velocity stays constant while its vertical velocity changes.", [
        "Once in flight, the only force is gravity (air resistance neglected)",
        "Gravity acts vertically, so the horizontal acceleration is zero",
        r"Zero horizontal acceleration means the horizontal velocity $v_0\cos\theta_0$ never changes",
        "The vertical velocity changes at the rate g, exactly as in free fall"])),
]

ppath = [
    DER("pt-der", "Equation of the path", r"$x = (v_0\cos\theta_0)t$ and $y = (v_0\sin\theta_0)t - \tfrac{1}{2}gt^2$",
        [(r"t = \frac{x}{v_0\cos\theta_0}", "time from the horizontal motion"),
         (r"y = v_0\sin\theta_0\,\frac{x}{v_0\cos\theta_0} - \frac{1}{2}g\left(\frac{x}{v_0\cos\theta_0}\right)^2", "put it into the vertical motion"),
         (r"y = (\tan\theta_0)\,x - \frac{g}{2(v_0\cos\theta_0)^2}\,x^2", r"$\sin\theta_0/\cos\theta_0 = \tan\theta_0$")],
        r"y = (\tan\theta_0)\,x - \frac{g}{2(v_0\cos\theta_0)^2}\,x^2",
        quick=r"$y = x\tan\theta_0 - \dfrac{g\,x^2}{2v_0^2\cos^2\theta_0}$: a parabola.", c=["path-equation"]),
    P("pt-p1", r"With $g$, $v_0$ and $\theta_0$ fixed, this has the form $y = ax - bx^2$ ($a$, $b$ constants): the equation of a "
               r"**parabola**. So ==the path of a projectile is a parabola==, opening downward ({{@fig-3-17:path|see Fig. 3.17}}).", c=["path-equation"]),
    TIP("pt-tip", r"For a path $y = ax - bx^2$, the projectile is back at $y = 0$ when $x(a - bx) = 0$, i.e. at $x = a/b$: that is the range. "
                  r"And $a = \tan\theta_0$ gives the launch angle."),
    CHK("pt-chk", [
        ("The path of a projectile (no air resistance) is a:", ["straight line", "circle", "parabola", "ellipse"], 2,
         r"$y = ax - bx^2$ is a parabola."),
        (r"A projectile's path is $y = ax - bx^2$. Its horizontal range is:", [r"$a/b$", r"$b/a$", r"$a + b$", r"$ab$"], 0,
         r"$y = 0$ at $x = 0$ and at $x = a/b$."),
    ]),
]

ptm = [
    DER("tm-der", "Time to reach the maximum height", r"$v_y = v_0\sin\theta_0 - gt$; at the top $v_y = 0$",
        [(r"0 = v_0\sin\theta_0 - g\,t_m", "the vertical velocity is zero at the highest point"),
         (r"g\,t_m = v_0\sin\theta_0", "rearrange, then divide by g")],
        r"t_m = \frac{v_0\sin\theta_0}{g}", quick=r"$t_m = v_0\sin\theta_0/g$.", c=["time-max-height"]),
    P("tm-p1", r"Only the **vertical** part of the launch velocity matters: gravity removes $g$ m/s of vertical speed every second, so "
               r"it takes $v_0\sin\theta_0/g$ seconds to remove all of it.", c=["time-max-height"]),
    CHK("tm-chk", [
        (r"A ball is thrown at 20 m/s at $30^\circ$ above the horizontal ($g = 10$ m/s$^2$). It reaches its highest point after:", ["2 s", "1 s", "1.73 s", "0.5 s"], 1,
         r"$t_m = 20 \times 0.5/10 = 1$ s."),
        ("Two balls are thrown with the same vertical component of velocity but different horizontal components. Their times to reach the top are:",
         ["equal", "greater for the faster one", "smaller for the faster one", "cannot be compared"], 0,
         r"$t_m$ depends only on the vertical component."),
    ]),
]

ptf = [
    DER("tf-der", "Time of flight", r"launched from and landing at the same level, $y = 0$",
        [(r"0 = (v_0\sin\theta_0)\,T_f - \tfrac{1}{2}g\,T_f^2", "put y = 0 in the vertical motion"),
         (r"T_f\left(v_0\sin\theta_0 - \tfrac{1}{2}g\,T_f\right) = 0", r"factorise; $T_f = 0$ is the launch")],
        r"T_f = \frac{2v_0\sin\theta_0}{g} = 2t_m", quick=r"$T_f = 2v_0\sin\theta_0/g = 2t_m$ (same launch and landing level).",
        c=["time-of-flight"]),
    P("tf-p1", r"$T_f = 2t_m$ is exactly what the **symmetry** of the parabola suggests: the way down takes as long as the way up.",
      c=["time-of-flight"]),
    EX("tf-ex1", r"**Example 3.7** A hiker on a cliff 490 m above the ground throws a stone **horizontally** at 15 m s$^{-1}$. Find the time to "
                 r"reach the ground and the speed on hitting it ($g = 9.8$ m s$^{-2}$).", [
        r"Origin at the cliff edge, $x$ along the throw, $y$ up. Then $v_{0x} = 15$ m/s, $v_{0y} = 0$, $a_y = -9.8$ m/s$^2$.",
        r"Vertical motion only (it starts with zero vertical velocity): $-490 = -\tfrac{1}{2}(9.8)t^2$ gives $t = 10$ s.",
        r"At impact: $v_x = 15$ m/s (unchanged), $v_y = 0 - 9.8 \times 10 = -98$ m/s.",
        r"Speed $= \sqrt{15^2 + 98^2} \approx 99$ m/s. It lands $15 \times 10 = 150$ m from the foot of the cliff ({{@extra-cliff-throw:path|its path}}).",
    ], c=["horizontal-throw"]),
    BF("phy11-03-extra-cliff-throw", r"Thrown horizontally at 15 m/s from 490 m: {{@extra-cliff-throw:path|it falls for 10 s and lands 150 m out}}. Play it: $v_x$ never changes "
       r"while $v_y$ grows.", c=["horizontal-throw"]),
    TRAP("tf-tr1", r"For a body thrown **horizontally**, the time of fall depends **only on the height**, $t = \sqrt{2h/g}$, not on the "
                   r"horizontal speed. A bullet fired horizontally and one dropped at the same moment from the same height land together.",
         quick=r"Horizontal throw: $t = \sqrt{2h/g}$, independent of the horizontal speed.", c=["horizontal-throw"]),
    CHK("tf-chk", [
        (r"A ball is thrown at 20 m/s at $45^\circ$. It returns to the launch level after:", [r"$20/g$", r"$20\sqrt{2}/g$", r"$10\sqrt{2}/g$", r"$40/g$"], 1,
         r"$T_f = 2 \times 20 \times \sin 45^\circ/g = 20\sqrt{2}/g$."),
        (r"A stone is thrown horizontally from a 20 m high roof ($g = 10$ m/s$^2$). It reaches the ground after:", ["1 s", "2 s", "4 s", "it depends on the throwing speed"], 1,
         r"$t = \sqrt{2 \times 20/10} = 2$ s, whatever the horizontal speed."),
    ]),
]

phm = [
    DER("hm-der", "Maximum height", r"put $t = t_m = v_0\sin\theta_0/g$ in $y = (v_0\sin\theta_0)t - \tfrac{1}{2}gt^2$",
        [(r"h_m = v_0\sin\theta_0\left(\frac{v_0\sin\theta_0}{g}\right) - \frac{g}{2}\left(\frac{v_0\sin\theta_0}{g}\right)^2", "substitute"),
         (r"h_m = \frac{(v_0\sin\theta_0)^2}{g} - \frac{(v_0\sin\theta_0)^2}{2g}", "simplify both terms")],
        r"h_m = \frac{(v_0\sin\theta_0)^2}{2g}", quick=r"$h_m = \dfrac{v_0^2\sin^2\theta_0}{2g}$.", c=["max-height"]),
    P("hm-p1", r"This is just $v_{0y}^2/2g$, the height a ball thrown **straight up** with speed $v_{0y}$ would reach (Chapter 2). The "
               r"horizontal motion plays no part. The height is greatest for a vertical throw ($\theta_0 = 90^\circ$): $h = v_0^2/2g$.",
      c=["max-height"]),
    EX("hm-ex1", r"**Example 3.8** A cricket ball is thrown at 28 m s$^{-1}$ at $30^\circ$ above the horizontal. Find (a) the maximum height, "
                 r"(b) the time to return to the same level, (c) the horizontal distance to that point.", [
        r"(a) $h_m = \dfrac{(28\sin 30^\circ)^2}{2 \times 9.8} = \dfrac{14 \times 14}{19.6} = 10.0$ m.",
        r"(b) $T_f = \dfrac{2 \times 28 \times \sin 30^\circ}{9.8} = \dfrac{28}{9.8} \approx 2.9$ s.",
        r"(c) $R = \dfrac{28^2\sin 60^\circ}{9.8} = \dfrac{784 \times 0.866}{9.8} \approx 69$ m ({{@extra-cricket-ball:path|the whole flight}}).",
    ], c=["max-height", "range"]),
    BF("phy11-03-extra-cricket-ball", r"{{@extra-cricket-ball:path|Greatest height 10 m, back to the same level after 2.9 s, 69 m away}}; "
       r"{{@extra-cricket-ball:velocities|the velocity arrows}} show $v_x$ unchanged. Change the speed and the angle "
       r"and watch all three change.", c=["max-height", "range"]),
    CHK("hm-chk", [
        (r"A projectile is launched at 20 m/s at $30^\circ$ ($g = 10$ m/s$^2$). Its maximum height is:", ["20 m", "10 m", "5 m", "2.5 m"], 2,
         r"$h_m = (20 \times 0.5)^2/20 = 100/20 = 5$ m."),
        ("Two bodies are thrown at 45° and 60° and reach the same maximum height. The ratio of their launch speeds is:",
         [r"$\sqrt{3} : \sqrt{2}$", r"$\sqrt{2} : \sqrt{3}$", r"$1 : 1$", r"$3 : 2$"], 0,
         r"Equal $v_0\sin\theta_0$: $v_1 \sin 45^\circ = v_2 \sin 60^\circ$, so $v_1 : v_2 = \sin 60^\circ : \sin 45^\circ = \sqrt{3} : \sqrt{2}$."),
    ]),
]

prange = [
    DER("rg-der", "Horizontal range", r"the horizontal distance covered during the time of flight $T_f = 2v_0\sin\theta_0/g$",
        [(r"R = (v_0\cos\theta_0)\,T_f", "horizontal motion is uniform"),
         (r"R = v_0\cos\theta_0 \cdot \frac{2v_0\sin\theta_0}{g}", "substitute the time of flight"),
         (r"2\sin\theta_0\cos\theta_0 = \sin 2\theta_0", "double-angle identity")],
        r"R = \frac{v_0^2\sin 2\theta_0}{g}", quick=r"$R = \dfrac{v_0^2\sin 2\theta_0}{g}$ (same launch and landing level).", c=["range"]),
    FX("rg-fx", "Maximum range", r"R_m = \frac{v_0^2}{g}\quad\text{at }\theta_0 = 45^\circ",
       quick=r"$R$ is largest at $\theta_0 = 45^\circ$: $R_m = v_0^2/g$.",
       note=r"$\sin 2\theta_0$ is at most 1, when $2\theta_0 = 90^\circ$.", c=["range"]),
    EX("rg-ex1", r"**Example 3.6** Galileo stated that \"for elevations which exceed or fall short of $45^\circ$ by equal amounts, the ranges "
                 r"are equal\". Prove it.", [
        r"For $\theta_0 = 45^\circ + \alpha$ and $45^\circ - \alpha$, $2\theta_0 = 90^\circ + 2\alpha$ and $90^\circ - 2\alpha$.",
        r"$\sin(90^\circ + 2\alpha) = \sin(90^\circ - 2\alpha) = \cos 2\alpha$.",
        r"So $R = v_0^2\sin 2\theta_0/g$ is the same for both angles: {{@extra-complementary-angles:others|the $30^\circ$ and $60^\circ$ paths}} "
        r"land together, while {{@extra-complementary-angles:path|$45^\circ$}} goes farthest.",
    ], c=["complementary"]),
    BF("phy11-03-extra-complementary-angles", r"Same speed, three angles: {{@extra-complementary-angles:others|$30^\circ$ and $60^\circ$}} "
       r"($45^\circ \mp 15^\circ$) land at the same point; {{@extra-complementary-angles:path|$45^\circ$ goes farthest}}.", c=["complementary"]),
    T("rg-t1", ["", r"Lower angle ($45^\circ - \alpha$)", r"Higher angle ($45^\circ + \alpha$)"], [
        ["Range", "same", "same"],
        ["Maximum height", "lower", "higher"],
        ["Time of flight", "shorter", "longer"],
    ], title=r"Complementary angles ($\theta$ and $90^\circ - \theta$): same range, different flights", quick=r"$\theta$ and $90^\circ - \theta$: same range; the higher angle flies higher and longer.",
       c=["complementary"]),
    TRAP("rg-tr1", r"$R = v_0^2\sin 2\theta_0/g$, $T_f$ and $h_m$ are for **landing at the launch level**. For a stone thrown from a cliff or a "
                   r"building, work it out from $x(t)$ and $y(t)$ instead (as in Example 3.7).",
         quick="Range, time of flight and height formulas assume landing at the launch level.", c=["range"]),
    TOP("rg-top", r"A projectile's range equals its maximum height. Find the launch angle.", r"Set the two formulas equal; $\theta = 76^\circ$.",
        r"$\dfrac{2v_0^2\sin\theta_0\cos\theta_0}{g} = \dfrac{v_0^2\sin^2\theta_0}{2g}$ gives $4\cos\theta_0 = \sin\theta_0$, so "
        r"$\tan\theta_0 = 4$ and $\theta_0 = \tan^{-1}4 \approx 76^\circ$.",
        r"The topper writes $\sin 2\theta_0$ as $2\sin\theta_0\cos\theta_0$ so that $v_0$ and $g$ cancel cleanly.", c=["range"]),
    CHK("rg-chk", [
        (r"A missile is fired at 20 m/s for maximum range ($g = 10$ m/s$^2$). The range is:", ["20 m", "40 m", "50 m", "60 m"], 1,
         r"$R_m = v_0^2/g = 400/10 = 40$ m."),
        ("A projectile fired at 15° has a range of 50 m. With the same speed at 45°, its range is:", ["60 m", "71 m", "100 m", "141 m"], 2,
         r"$\sin 30^\circ = 0.5$ gives 50 m, so $v_0^2/g = 100$ m: the 45° range."),
        (r"For the same speed, which pair of angles gives equal ranges?", ["20° and 40°", "30° and 60°", "45° and 90°", "10° and 50°"], 1,
         r"Complementary angles: $\sin 60^\circ = \sin 120^\circ$."),
    ], explain=(r"Explain why the range is greatest at a launch angle of $45^\circ$.", [
        r"$R = v_0^2\sin 2\theta_0/g$ for a given launch speed",
        r"$\sin 2\theta_0$ has its greatest value, 1, when $2\theta_0 = 90^\circ$",
        r"So $\theta_0 = 45^\circ$ and $R_m = v_0^2/g$",
        r"Physically, $45^\circ$ is the best balance between horizontal speed ($\cos$) and time in the air ($\sin$)"])),
]

concepts_39 = {
    "projectile": con("pj-d1", "Projectile", "Moving under gravity alone after being thrown."),
    "projectile-equations": con("pj-t1", "Projectile equations", "x = v0 cos θ0 t; y = v0 sin θ0 t − ½gt²; vx constant."),
    "projectile-features": con("pj-l1", "Key features", "Top: vy = 0, minimum speed v0 cos θ0, a = g down."),
    "path-equation": con("pt-der", "Path is a parabola", "y = x tan θ0 − g x²/(2 v0² cos² θ0)."),
    "time-max-height": con("tm-der", "Time to the top", "tm = v0 sin θ0 / g."),
    "time-of-flight": con("tf-der", "Time of flight", "Tf = 2 v0 sin θ0 / g = 2 tm."),
    "horizontal-throw": con("tf-ex1", "Thrown horizontally", "Fall time √(2h/g), independent of the horizontal speed."),
    "max-height": con("hm-der", "Maximum height", "hm = v0² sin² θ0 / 2g."),
    "range": con("rg-der", "Range", "R = v0² sin 2θ0 / g; maximum v0²/g at 45°."),
    "complementary": con("rg-t1", "Complementary angles", "θ and 90° − θ give the same range."),
}

NOTE_39 = note("3.9", "c8789d9a-a82f-410a-9d22-29fc2a29c1e7", "Projectile motion", [
    sub("projectile-intro", "e1ec8d2c-e7a1-4b1f-a444-5f29ac2d01b8", "What a projectile is and how it moves", pintro),
    sub("path", "f94116ac-1dff-46af-bc1d-91b452be147b", "Equation of the path: a parabola", ppath),
    sub("time-max-height", "cd82b4cc-b35f-4df4-8d96-c1edb991b5b5", "Time to reach the maximum height", ptm),
    sub("time-of-flight", "e66e0d29-e115-4ff1-9cf6-cdc7fef3a251", "Time of flight", ptf),
    sub("max-height", "e39f37c3-38f3-42e5-acae-76db575a6438", "Maximum height", phm),
    sub("range", "419cb7d1-e9db-4ab9-a417-66a93542ebc5", "Horizontal range", prange),
], concepts_39, [
    r"Projectile = uniform motion horizontally ($a_x = 0$) + free fall vertically ($a_y = -g$), sharing one clock.",
    r"$x = (v_0\cos\theta_0)t$, $y = (v_0\sin\theta_0)t - \tfrac{1}{2}gt^2$; the path is a parabola.",
    r"$t_m = v_0\sin\theta_0/g$, $T_f = 2t_m$, $h_m = v_0^2\sin^2\theta_0/2g$.",
    r"$R = v_0^2\sin 2\theta_0/g$, largest ($v_0^2/g$) at $45^\circ$; $\theta$ and $90^\circ - \theta$ give equal ranges.",
    r"At the top: velocity $v_0\cos\theta_0$ (minimum speed), acceleration still $g$ downward.",
    r"Thrown horizontally from height $h$: fall time $\sqrt{2h/g}$, whatever the horizontal speed.",
    "These range/height/time formulas assume landing at the launch level and no air resistance.",
])

# ============================================================== 3.10 Uniform circular motion
ucm = [
    D("uc-d1", "Uniform circular motion", r"Motion along a circle at **constant speed**. \"Uniform\" refers to the **speed**; the "
      r"**velocity** is not constant, because its direction (along the tangent) turns all the time.",
      quick="Uniform circular motion: constant speed, continuously changing direction.", c=["ucm"]),
    P("uc-p1", r"A changing velocity means an **acceleration**, even at constant speed. Two questions: which way does it point, and how "
               r"big is it?", c=["ucm"]),
    BF("phy11-03-fig-3-18", r"{{@fig-3-18/a:v|$\mathbf{v}$ at P and $\mathbf{v'}$ at P′}} are tangents; {{@fig-3-18/a:triangle|$\Delta\mathbf{v}$ "
       r"(triangle law)}} points into the circle. As $\Delta t$ shrinks from (a) to (c), $\Delta\mathbf{v}$, and so "
       r"{{@fig-3-18/c:a|the acceleration, points at the centre}}.", c=["centripetal-direction"]),
    L("uc-l1", [
        r"{{@fig-3-18/a:v|$\mathbf{v}$}} is perpendicular to {{@fig-3-18/a:r|the radius $\mathbf{r}$}} at P, and $\mathbf{v'}$ to $\mathbf{r'}$ at P′.",
        r"So {{@fig-3-18/a:triangle|$\Delta\mathbf{v}$}} is perpendicular to {{@fig-3-18/a:dr|$\Delta\mathbf{r}$ (the chord PP′)}}, and placed on "
        r"the bisector of the angle between $\mathbf{r}$ and $\mathbf{r'}$ it **points towards the centre**.",
        r"As $\Delta t \to 0$, P′ merges with P and {{@fig-3-18/c:a|the acceleration at P points **exactly at the centre**}}, at every point of the circle.",
    ], style="number", title="Why the acceleration points at the centre", quick=r"$\Delta\mathbf{v}$ points inward; in the limit $\mathbf{a}$ is along the radius, towards the centre.",
       c=["centripetal-direction"]),
    DER("uc-der", "Magnitude of the centripetal acceleration", r"radius $R$, speed $v$; angle $\Delta\theta$ between $\mathbf{r}$ and $\mathbf{r'}$",
        [(r"\frac{|\Delta\mathbf{v}|}{v} = \frac{|\Delta\mathbf{r}|}{R}", r"{{@fig-3-18/a:dr|triangle CPP′ ($\mathbf{r}$, $\mathbf{r'}$, $\Delta\mathbf{r}$)}} and {{@fig-3-18/a:triangle|the triangle of $\mathbf{v}$, "
         r"$\mathbf{v'}$, $\Delta\mathbf{v}$}} are similar: both isosceles with the same angle $\Delta\theta$"),
         (r"a = \lim_{\Delta t\to 0}\frac{|\Delta\mathbf{v}|}{\Delta t} = \frac{v}{R}\lim_{\Delta t\to 0}\frac{|\Delta\mathbf{r}|}{\Delta t}", r"$|\Delta\mathbf{v}| = (v/R)|\Delta\mathbf{r}|$"),
         (r"\lim_{\Delta t\to 0}\frac{|\Delta\mathbf{r}|}{\Delta t} = v", r"for small $\Delta t$ the chord equals the arc, $|\Delta\mathbf{r}| \approx v\Delta t$")],
        r"a_c = \frac{v^2}{R}", quick=r"$a_c = v^2/R$, directed towards the centre.", c=["centripetal-magnitude"]),
    P("uc-p2", r"This is the **centripetal** (\"centre-seeking\", a word coined by Newton) acceleration. The Dutch scientist "
               r"Christiaan Huygens published the first thorough analysis of it in 1673, though Newton probably knew it some years earlier. Its **magnitude** $v^2/R$ is "
               r"constant, but {{@extra-circular-play:a|its **direction** keeps turning to face the centre}}, so ==centripetal acceleration is not a constant vector==. "
               r"That is why the constant-acceleration equations of Section 3.8 cannot be used here.", c=["centripetal-magnitude"]),
    BF("phy11-03-extra-circular-play", r"Press Play: the speed stays the same but {{@extra-circular-play:v|the velocity}} keeps turning, so "
       r"there is {{@extra-circular-play:a|an acceleration, always towards the centre}}.", c=["centripetal-direction"]),
    D("uc-d2", "Angular speed", r"As the object goes from P to P′ {{@extra-circular-play:r|the radius}} turns through the **angular distance** $\Delta\theta$. The "
      r"angular speed is the rate of turning, $\omega = \dfrac{\Delta\theta}{\Delta t}$ (in rad/s). Since the arc $\Delta s = R\,\Delta\theta$, "
      r"the linear speed is $v = R\omega$.", r"\omega = \frac{\Delta\theta}{\Delta t},\qquad v = R\omega",
      quick=r"$\omega = \Delta\theta/\Delta t$ (rad/s); $v = R\omega$.", c=["angular-speed"]),
    T("uc-t1", ["Quantity", "In terms of $v$", r"In terms of $\omega$", r"In terms of $T$ or $\nu$"], [
        ["Speed $v$", "$v$", r"$R\omega$", r"$2\pi R/T = 2\pi R\nu$"],
        [r"Angular speed $\omega$", r"$v/R$", r"$\omega$", r"$2\pi/T = 2\pi\nu$"],
        [r"Centripetal acceleration $a_c$", r"$v^2/R$", r"$\omega^2 R$", r"$4\pi^2\nu^2 R = 4\pi^2R/T^2$"],
    ], title=r"One table for every circular-motion formula ($T$ = period, time for one revolution; $\nu = 1/T$ = frequency)",
       quick=r"$v = R\omega = 2\pi R\nu$; $\omega = 2\pi\nu = 2\pi/T$; $a_c = v^2/R = \omega^2 R = 4\pi^2\nu^2R$.", c=["circular-formulas"]),
    EX("uc-ex1", r"**Example 3.9** An insect in a circular groove of radius 12 cm completes 7 revolutions in 100 s at steady speed. (a) Find "
                 r"its angular and linear speeds. (b) Is its acceleration a constant vector? Find its magnitude.", [
        r"Period $T = 100/7$ s, so $\omega = 2\pi/T = 2\pi \times 7/100 \approx 0.44$ rad/s.",
        r"$v = \omega R = 0.44 \times 12 \approx 5.3$ cm/s, along the tangent at each point.",
        r"(b) The acceleration always points to the centre, so its **direction changes**: it is **not** a constant vector.",
        r"Its magnitude is constant: $a = \omega^2R = (0.44)^2 \times 12 \approx 2.3$ cm/s$^2$.",
    ], c=["circular-formulas"]),
    EX("uc-ex2", r"A stone on an 80 cm string is whirled in a horizontal circle at constant speed, making 14 revolutions in 25 s. Find "
                 r"the magnitude and direction of its acceleration. (Exercise 3.14)", [
        r"$\nu = 14/25 = 0.56$ rev/s, so $\omega = 2\pi\nu \approx 3.52$ rad/s.",
        r"$a_c = \omega^2R = (3.52)^2 \times 0.80 \approx 9.9$ m/s$^2$, along the string towards the centre of the circle.",
    ], c=["circular-formulas"]),
    TRAP("uc-tr1", r"The acceleration points to the centre **only when the speed is constant**. If the speed is changing, there is also an "
                   r"acceleration along the tangent, and the total acceleration is no longer aimed at the centre.",
         quick="Towards the centre only for constant speed.", c=["centripetal-direction"]),
    TOP("uc-top", "Is the average acceleration of a body in uniform circular motion, over one full revolution, zero?",
        "No, it always has centripetal acceleration.",
        r"Yes. Average acceleration $= \Delta\mathbf{v}/\Delta t$, and after one full revolution the velocity is back to the same value, so "
        r"$\Delta\mathbf{v} = \mathbf{0}$ and the average acceleration is the null vector, even though the instantaneous acceleration $v^2/R$ "
        r"never vanishes.", "The topper separates average from instantaneous acceleration.", c=["centripetal-magnitude"]),
    CHK("uc-chk", [
        ("In uniform circular motion, which of these stays constant?", ["velocity", "acceleration (as a vector)", "speed", "momentum"], 2,
         "Only the magnitude of the velocity is constant; v, a and momentum change direction."),
        ("A particle moves in a circle of radius 5 cm at constant speed with period 0.2π s. Its acceleration is:", [r"5 m/s$^2$", r"15 m/s$^2$", r"25 m/s$^2$", r"36 m/s$^2$"], 0,
         r"$\omega = 2\pi/T = 10$ rad/s; $a = \omega^2R = 100 \times 0.05 = 5$ m/s$^2$."),
        ("Two particles move in circles of radii r₁ and r₂ with the same angular speed. The ratio of their centripetal accelerations is:",
         [r"$1:1$", r"$r_1:r_2$", r"$r_2:r_1$", r"$r_1^2:r_2^2$"], 1, r"$a = \omega^2r \propto r$ for the same $\omega$."),
        ("The speed of a body in a circle is doubled and its angular speed halved. Its centripetal acceleration:", ["doubles", "halves", "stays the same", "becomes four times"], 2,
         r"$a_c = v\omega$; doubling $v$ and halving $\omega$ leaves it unchanged."),
    ], explain=("Explain why a body moving in a circle at constant speed is accelerated, and say where the acceleration points.", [
        "Velocity is a vector: its direction is along the tangent, which turns as the body goes round",
        "A change in direction is a change in velocity, so there is an acceleration",
        r"The change in velocity $\Delta\mathbf{v}$ points into the circle; in the limit it points at the centre",
        r"Its magnitude is $v^2/R = \omega^2 R$, constant, but its direction keeps changing"])),
]

concepts_310 = {
    "ucm": con("uc-d1", "Uniform circular motion", "Constant speed, changing direction: accelerated."),
    "centripetal-direction": con("uc-l1", "Direction of acceleration", "Towards the centre (constant speed only)."),
    "centripetal-magnitude": con("uc-der", "Centripetal acceleration", "a = v²/R; constant size, not a constant vector."),
    "angular-speed": con("uc-d2", "Angular speed", "ω = Δθ/Δt; v = Rω."),
    "circular-formulas": con("uc-t1", "All the formulas", "v = Rω = 2πRν; a = v²/R = ω²R = 4π²ν²R."),
}

NOTE_310 = note("3.10", "b3815c1e-9275-470f-b258-052beec02e5b", "Uniform circular motion", [
    sub("uniform-circular", "b5a034ec-f236-4767-a25f-2c9e4bfdcc10", "Uniform circular motion and centripetal acceleration", ucm),
], concepts_310, [
    "Uniform circular motion: constant speed, but the velocity's direction turns, so the body accelerates.",
    r"The acceleration points towards the centre: centripetal, $a_c = v^2/R$.",
    "Its magnitude is constant; its direction is not: it is not a constant vector.",
    r"$\omega = \Delta\theta/\Delta t$, $v = R\omega$, $a_c = \omega^2R$.",
    r"$T$ = time per revolution, $\nu = 1/T$: $\omega = 2\pi\nu$, $v = 2\pi R\nu$, $a_c = 4\pi^2\nu^2R$.",
    "The acceleration is aimed at the centre only when the speed is constant.",
])
