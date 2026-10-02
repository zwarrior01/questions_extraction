from build import *

# ============================================================== 3.7 Motion in a plane
position = [
    P("mp-p1", r"Now the vector tools describe motion. Fix an origin O and $x$-, $y$-axes. A particle at the point $(x, y)$ has the "
               r"**position vector**", c=["position"]),
    FX("mp-fx1", "Position vector in a plane", r"\mathbf{r} = x\hat{i} + y\hat{j}",
       quick=r"$\mathbf{r} = x\hat{i} + y\hat{j}$: the components of $\mathbf{r}$ are the coordinates.",
       where=[["x, y", "the coordinates of the particle = the components of r"]], c=["position"]),
    D("mp-d1", "Displacement in a plane", r"If the particle moves from P ({{@fig-3-12/b:r|position $\mathbf{r}$}}, time $t$) to P′ ({{@fig-3-12/b:r2|position $\mathbf{r'}$}}, "
      r"time $t'$), its displacement is {{@fig-3-12/b:dr|$\Delta\mathbf{r} = \mathbf{r'} - \mathbf{r}$}}, directed **from P to P′**. In components each "
      r"coordinate simply changes: $\Delta\mathbf{r} = \Delta x\,\hat{i} + \Delta y\,\hat{j}$ with $\Delta x = x' - x$, $\Delta y = y' - y$.",
      r"\Delta\mathbf{r} = \mathbf{r'} - \mathbf{r} = \Delta x\,\hat{i} + \Delta y\,\hat{j}",
      quick=r"$\Delta\mathbf{r} = \mathbf{r'} - \mathbf{r} = \Delta x\,\hat{i} + \Delta y\,\hat{j}$ (Eqs. 3.25, 3.26).", c=["displacement-2d"]),
    BF("phy11-03-fig-3-12", r"(a) {{@fig-3-12/a:r|The position vector $\mathbf{r} = x\hat{i} + y\hat{j}$}}. (b) {{@fig-3-12/b:dr|The "
       r"displacement $\Delta\mathbf{r}$}} from P to P′ along the chord, and {{@fig-3-12/b:direction|the average velocity, which points the same way}}.", c=["displacement-2d"]),
    EX("mp-ex1", r"A particle is at $(2\text{ m}, 3\text{ m})$ at $t = 0$ and at $(13\text{ m}, 14\text{ m})$ at $t = 5$ s. Find its displacement "
                 r"and average velocity over these 5 s.", [
        r"$\Delta\mathbf{r} = (13 - 2)\hat{i} + (14 - 3)\hat{j} = 11\hat{i} + 11\hat{j}$ m.",
        r"$\bar{\mathbf{v}} = \dfrac{\Delta\mathbf{r}}{\Delta t} = \dfrac{11\hat{i} + 11\hat{j}}{5} = 2.2\hat{i} + 2.2\hat{j}$ m/s, at $45^\circ$ to the $x$-axis.",
        r"Only the end positions matter: where the particle was at $t = 2$ s does not change the answer.",
    ], c=["displacement-2d"]),
    CHK("mp-chk", [
        (r"A particle moves from $(1, 2)$ m to $(4, 6)$ m. The magnitude of its displacement is:", ["5 m", "7 m", "3 m", "13 m"], 0,
         r"$\Delta\mathbf{r} = 3\hat{i} + 4\hat{j}$, magnitude $\sqrt{9 + 16} = 5$ m."),
        ("Starting at the origin, a particle moves in a straight line to $(\\sqrt{3}, 3)$. The angle its path makes with the x-axis is:",
         ["30°", "45°", "60°", "90°"], 2, r"$\tan\theta = 3/\sqrt{3} = \sqrt{3}$, so $\theta = 60^\circ$."),
    ]),
]

velocity = [
    D("ve-d1", "Average velocity", r"The displacement divided by the time taken: $\bar{\mathbf{v}} = \dfrac{\Delta\mathbf{r}}{\Delta t} = "
      r"\dfrac{\Delta x}{\Delta t}\hat{i} + \dfrac{\Delta y}{\Delta t}\hat{j}$. It is a vector {{@fig-3-12/b:direction|**in the direction of** $\Delta\mathbf{r}$}}.",
      r"\bar{\mathbf{v}} = \frac{\Delta\mathbf{r}}{\Delta t}", quick=r"$\bar{\mathbf{v}} = \Delta\mathbf{r}/\Delta t$, along $\Delta\mathbf{r}$.",
      c=["average-velocity"]),
    D("ve-d2", "Velocity (instantaneous)", r"The limit of the average velocity as the time interval shrinks to zero: "
      r"$\mathbf{v} = \lim_{\Delta t \to 0}\dfrac{\Delta\mathbf{r}}{\Delta t} = \dfrac{d\mathbf{r}}{dt}$.",
      r"\mathbf{v} = \lim_{\Delta t \to 0}\frac{\Delta\mathbf{r}}{\Delta t} = \frac{d\mathbf{r}}{dt}",
      quick=r"$\mathbf{v} = d\mathbf{r}/dt$; it is **tangent to the path**, in the direction of motion.", c=["velocity-tangent"]),
    BF("phy11-03-fig-3-13", r"As $\Delta t$ shrinks from (a) to (c), {{@fig-3-13/a:dr|$\Delta\mathbf{r}$}} shrinks and turns; in the limit (d) "
       r"{{@fig-3-13/d:direction|it lies along the tangent}}. Press Play to watch P′ slide towards P.", c=["velocity-tangent"]),
    P("ve-p1", r"Why the tangent? {{@fig-3-13/a:dr|$\Delta\mathbf{r}$ is a **chord**}} of {{@fig-3-13/a:path|the path}} from P to P′. "
               r"As P′ moves closer to P the chord turns ({{@fig-3-13/b:dr|b}}, {{@fig-3-13/c:dr|c}}), and in the limit it lines up with "
               r"{{@fig-3-13/d:direction|the **tangent at P**}}. The velocity therefore always points ==along the tangent to the "
               r"path, in the direction of motion==.", c=["velocity-tangent"]),
    DER("ve-der", "Velocity in components", r"$\mathbf{r} = x\hat{i} + y\hat{j}$ with $x(t)$ and $y(t)$ known",
        [(r"\mathbf{v} = \lim_{\Delta t \to 0}\left(\frac{\Delta x}{\Delta t}\hat{i} + \frac{\Delta y}{\Delta t}\hat{j}\right)", "average velocity in components, then the limit"),
         (r"\mathbf{v} = \hat{i}\frac{dx}{dt} + \hat{j}\frac{dy}{dt}", r"$\hat{i}$ and $\hat{j}$ are constant, so the limit acts on each component")],
        r"\mathbf{v} = v_x\hat{i} + v_y\hat{j},\quad v_x = \frac{dx}{dt},\; v_y = \frac{dy}{dt}",
        quick=r"$v_x = dx/dt$, $v_y = dy/dt$; $v = \sqrt{v_x^2 + v_y^2}$, $\tan\theta = v_y/v_x$.", c=["velocity-components"]),
    BF("phy11-03-fig-3-14", r"{{@fig-3-14:v|The velocity $\mathbf{v}$}} at a point and {{@fig-3-14:components|its components: "
       r"$v_x = v\cos\theta$, $v_y = v\sin\theta$}}.",
       c=["velocity-components"]),
    FX("ve-fx", "Speed and direction of motion", r"v = \sqrt{v_x^2 + v_y^2},\qquad \tan\theta = \frac{v_y}{v_x}",
       quick=r"$v = \sqrt{v_x^2 + v_y^2}$; $\theta = \tan^{-1}(v_y/v_x)$ with the $x$-axis.",
       where=[["v", r"speed, the magnitude of {{@fig-3-14:v|the velocity}}"], [r"\theta", "direction of motion, measured from the x-axis"],
              ["v_x, v_y", r"{{@fig-3-14:components|the components}} along the axes"]], c=["velocity-components"]),
    T("ve-t1", ["", "Average speed", "Magnitude of average velocity"], [
        ["Definition", "total path length ÷ time", "|displacement| ÷ time"],
        ["Depends on", "the whole path", "only the end points"],
        ["After one full lap", "not zero", "zero"],
        ["Relation", r"always $\ge$ the other", r"always $\le$ the other"],
    ], title="Average speed is not the size of average velocity", quick=r"Average speed $\ge |\bar{\mathbf{v}}|$; equal only for straight-line motion without reversal.",
       c=["average-velocity"]),
    P("ve-p2", r"**Velocities add as vectors.** A body given two velocities at once, $\mathbf{v_1}$ and $\mathbf{v_2}$ (rain falling while the wind "
               r"blows), moves with $\mathbf{v} = \mathbf{v_1} + \mathbf{v_2}$. Do not confuse this with the **velocity of object 1 relative "
               r"to object 2**, $\mathbf{v_{12}} = \mathbf{v_1} - \mathbf{v_2}$: how object 1 appears to move as seen from object 2 (both "
               r"velocities measured in the same frame).", c=["velocity-addition"]),
    EX("ve-ex1", r"A car makes one lap of a circular track of radius 100 m in 62.8 s at constant speed. Find the average speed and the "
                 r"average velocity for the lap.", [
        r"Path length $= 2\pi R = 2 \times 3.14 \times 100 = 628$ m, so average speed $= 628/62.8 = 10$ m/s.",
        r"After one lap the car is back at the start: displacement zero, so the **average velocity is zero**.",
    ], c=["average-velocity"]),
    TIP("ve-tip", r"Speeds are often given in km/h. Convert before mixing with metres and seconds: 1 km/h $= \tfrac{1000}{3600}$ m/s "
                  r"$= \tfrac{5}{18}$ m/s, so 36 km/h = 10 m/s and 54 km/h = 15 m/s (multiply by $\tfrac{5}{18}$; the other way, by $\tfrac{18}{5}$)."),
    TRAP("ve-tr1", r"Constant speed does **not** mean constant velocity. On a curved path the direction of $\mathbf{v}$ changes, so the "
                   r"velocity changes even if its magnitude does not.", quick="Curved path at constant speed: velocity still changes.",
         c=["velocity-tangent"]),
    CHK("ve-chk", [
        ("The velocity of a particle at any point of its path is:", ["along the radius of curvature", "along the tangent to the path, in the direction of motion",
          "perpendicular to the path", "along the displacement from the start"], 1, r"$\Delta\mathbf{r}$ turns into the tangent as $\Delta t \to 0$."),
        (r"$x = 3t$ and $y = 4t$ (metres, seconds). The speed of the particle is:", ["3 m/s", "4 m/s", "5 m/s", "7 m/s"], 2,
         r"$v_x = 3$, $v_y = 4$, so $v = \sqrt{9 + 16} = 5$ m/s."),
        ("For one complete lap of a circular track, which is zero?", ["average speed", "average velocity", "distance travelled", "both average speed and average velocity"], 1,
         "The displacement over a full lap is zero; the distance is not."),
    ], explain=("Explain why the velocity at a point is along the tangent to the path.", [
        r"Average velocity is along the displacement $\Delta\mathbf{r}$, a chord of the path from P to P′",
        r"As $\Delta t \to 0$, P′ approaches P and the chord turns",
        "In the limit the chord lies along the tangent at P",
        "So the instantaneous velocity is tangent to the path, in the direction of motion"])),
]

accel = [
    D("ac-d1", "Average acceleration", r"The change in velocity divided by the time taken: $\bar{\mathbf{a}} = \dfrac{\Delta\mathbf{v}}{\Delta t}$, "
      r"in the direction of {{@fig-3-15/a:triangle|$\Delta\mathbf{v} = \mathbf{v'} - \mathbf{v}$}} (found by the triangle law). In components: "
      r"$\bar{\mathbf{a}} = \dfrac{\Delta v_x}{\Delta t}\hat{i} + \dfrac{\Delta v_y}{\Delta t}\hat{j}$.",
      r"\bar{\mathbf{a}} = \frac{\Delta\mathbf{v}}{\Delta t}", quick=r"$\bar{\mathbf{a}} = \Delta\mathbf{v}/\Delta t$, along $\Delta\mathbf{v}$.",
      c=["average-acceleration"]),
    D("ac-d2", "Acceleration (instantaneous)", r"$\mathbf{a} = \lim_{\Delta t \to 0}\dfrac{\Delta\mathbf{v}}{\Delta t} = \dfrac{d\mathbf{v}}{dt} = "
      r"a_x\hat{i} + a_y\hat{j}$ with $a_x = \dfrac{dv_x}{dt}$, $a_y = \dfrac{dv_y}{dt}$.",
      r"\mathbf{a} = \frac{d\mathbf{v}}{dt},\quad a_x = \frac{dv_x}{dt},\; a_y = \frac{dv_y}{dt}",
      quick=r"$\mathbf{a} = d\mathbf{v}/dt$; $a_x = dv_x/dt$, $a_y = dv_y/dt$.", c=["acceleration"]),
    BF("phy11-03-fig-3-15", r"Average acceleration lies along {{@fig-3-15/a:triangle|$\Delta\mathbf{v} = \mathbf{v'} - \mathbf{v}$}}, made from "
       r"{{@fig-3-15/a:v|$\mathbf{v}$}} and {{@fig-3-15/a:v2|$\mathbf{v'}$}}; as $\Delta t$ shrinks, $\Delta\mathbf{v}$ turns, and in the limit (d) "
       r"{{@fig-3-15/d:direction|it gives the direction of the acceleration}}.", c=["acceleration"]),
    P("ac-p1", r"**A key difference from one dimension.** Along a line, velocity and acceleration are always on the same line (same or "
               r"opposite direction). In a plane, $\mathbf{v}$ and $\mathbf{a}$ can make **any angle from $0^\circ$ to $180^\circ$**: in a "
               r"projectile the angle changes continuously; in uniform circular motion it is always $90^\circ$.", c=["acceleration"]),
    L("ac-l1", [
        "**Speed changes, direction fixed** (car speeding up on a straight road): **a** along or against **v**.",
        "**Direction changes, speed fixed** (uniform circular motion): **a** perpendicular to **v**.",
        "**Both change** (a thrown ball): **a** at some other angle to **v**.",
    ], title="Three ways a velocity can change, and all three are acceleration", quick="Change in speed OR direction OR both = acceleration.",
       c=["acceleration"]),
    EX("ac-ex1", r"**Example 3.4** $\mathbf{r} = 3.0t\,\hat{i} + 2.0t^2\,\hat{j} + 5.0\,\hat{k}$ m ($t$ in s). (a) Find $\mathbf{v}(t)$ and $\mathbf{a}(t)$. "
                 r"(b) Find the magnitude and direction of $\mathbf{v}$ at $t = 1.0$ s.", [
        r"$\mathbf{v} = \dfrac{d\mathbf{r}}{dt} = 3.0\,\hat{i} + 4.0t\,\hat{j}$ m/s (the constant $5.0\hat{k}$ has zero derivative).",
        r"$\mathbf{a} = \dfrac{d\mathbf{v}}{dt} = 4.0\,\hat{j}$ m/s$^2$: magnitude 4.0 m/s$^2$ along $+y$, constant.",
        r"At $t = 1.0$ s: $\mathbf{v} = 3.0\,\hat{i} + 4.0\,\hat{j}$, so $v = \sqrt{3^2 + 4^2} = 5.0$ m/s.",
        r"Direction: $\theta = \tan^{-1}(4/3) \approx 53^\circ$ with the $x$-axis.",
    ], c=["acceleration"]),
    EX("ac-ex2", "A body moving east at 30 m/s is moving north at 40 m/s after 10 s. Find its average acceleration.", [
        r"Take east as $\hat{i}$, north as $\hat{j}$: $\mathbf{v} = 30\hat{i}$, $\mathbf{v'} = 40\hat{j}$.",
        r"$\Delta\mathbf{v} = \mathbf{v'} - \mathbf{v} = -30\hat{i} + 40\hat{j}$, magnitude $\sqrt{900 + 1600} = 50$ m/s.",
        r"$|\bar{\mathbf{a}}| = 50/10 = 5$ m/s$^2$, pointing north-west (between west and north). Note: subtracting the **speeds** (40 − 30) would wrongly give 1 m/s$^2$.",
    ], c=["average-acceleration"]),
    TRAP("ac-tr1", r"At the top of a thrown ball's path its velocity is horizontal (or zero, if thrown straight up), but its acceleration is "
                   r"still $g$ downward. Zero velocity does not mean zero acceleration.", quick="v = 0 at an instant does not mean a = 0.",
         c=["acceleration"]),
    CHK("ac-chk", [
        (r"$x = 5t - 2t^2$, $y = 10t$ (m, s). The acceleration at $t = 2$ s is:", ["0", r"$-4$ m/s$^2$ along x", r"$5$ m/s$^2$", r"$-8$ m/s$^2$ along x"], 1,
         r"$a_x = d^2x/dt^2 = -4$; $a_y = 0$. The acceleration is constant."),
        ("In motion in a plane, the angle between velocity and acceleration:", ["is always 0°", "is always 90°", "can be anything from 0° to 180°", "is always 180°"], 2,
         "Unlike one dimension, v and a need not lie on one line."),
    ]),
]

concepts_37 = {
    "position": con("mp-fx1", "Position vector", "r = x î + y ĵ."),
    "displacement-2d": con("mp-d1", "Displacement in a plane", "Δr = r′ − r = Δx î + Δy ĵ."),
    "average-velocity": con("ve-d1", "Average velocity", "Δr/Δt, along Δr; average speed ≥ |average velocity|."),
    "velocity-tangent": con("ve-d2", "Velocity", "dr/dt, tangent to the path."),
    "velocity-components": con("ve-der", "Velocity components", "vx = dx/dt, vy = dy/dt; v = √(vx² + vy²)."),
    "velocity-addition": con("ve-p2", "Adding velocities", "Resultant v1 + v2; relative velocity v12 = v1 − v2."),
    "average-acceleration": con("ac-d1", "Average acceleration", "Δv/Δt, along Δv."),
    "acceleration": con("ac-d2", "Acceleration", "dv/dt; any angle with v in a plane."),
}

NOTE_37 = note("3.7", "e4d825f7-920b-4654-8cae-a6190f8be6f4", "Motion in a plane", [
    sub("position-displacement", "16d649ab-22cf-4b95-a13f-d31e5140bbd1", "Position vector and displacement", position),
    sub("velocity", "9b7f5de4-5a23-4fec-b677-4cfb6cdfb603", "Velocity", velocity),
    sub("acceleration", "a52c38fb-f6f7-4148-af7b-fc133bf8e27c", "Acceleration", accel),
], concepts_37, [
    r"$\mathbf{r} = x\hat{i} + y\hat{j}$; $\Delta\mathbf{r} = \mathbf{r'} - \mathbf{r} = \Delta x\,\hat{i} + \Delta y\,\hat{j}$.",
    r"Average velocity $\Delta\mathbf{r}/\Delta t$ is along $\Delta\mathbf{r}$; average speed $\ge$ its magnitude.",
    r"Velocity $\mathbf{v} = d\mathbf{r}/dt$ is tangent to the path; $v_x = dx/dt$, $v_y = dy/dt$.",
    r"$v = \sqrt{v_x^2 + v_y^2}$, $\tan\theta = v_y/v_x$.",
    r"Acceleration $\mathbf{a} = d\mathbf{v}/dt$; average acceleration is along $\Delta\mathbf{v}$ (subtract vectors, not speeds).",
    r"In a plane, $\mathbf{v}$ and $\mathbf{a}$ can be at any angle from $0^\circ$ to $180^\circ$.",
    r"Relative velocity of 1 with respect to 2: $\mathbf{v_{12}} = \mathbf{v_1} - \mathbf{v_2}$.",
])

# ============================================================== 3.8 Motion in a plane with constant acceleration
const = [
    P("ca-p1", r"When the acceleration $\mathbf{a}$ is **constant** (same magnitude and direction all the time), the equations of "
               r"Chapter 2 carry over to a plane almost unchanged: they just become **vector** equations.", c=["const-a-equations"]),
    DER("ca-der1", "Velocity at time t", r"constant $\mathbf{a}$; velocity $\mathbf{v_0}$ at $t = 0$",
        [(r"\mathbf{a} = \frac{\mathbf{v} - \mathbf{v_0}}{t - 0}", "constant a: the average acceleration over any interval equals a"),
         (r"\mathbf{a}\,t = \mathbf{v} - \mathbf{v_0}", "multiply both sides by t")],
        r"\mathbf{v} = \mathbf{v_0} + \mathbf{a}t", quick=r"$\mathbf{v} = \mathbf{v_0} + \mathbf{a}t$; $v_x = v_{0x} + a_xt$, $v_y = v_{0y} + a_yt$.",
        c=["const-a-equations"]),
    DER("ca-der2", "Position at time t", r"positions $\mathbf{r_0}$ at $t = 0$ and $\mathbf{r}$ at $t$",
        [(r"\mathbf{r} - \mathbf{r_0} = \frac{\mathbf{v_0} + \mathbf{v}}{2}\,t", "constant a: the average velocity is the mean of the end velocities"),
         (r"\mathbf{r} - \mathbf{r_0} = \frac{\mathbf{v_0} + (\mathbf{v_0} + \mathbf{a}t)}{2}\,t", r"substitute $\mathbf{v} = \mathbf{v_0} + \mathbf{a}t$"),
         (r"\mathbf{r} - \mathbf{r_0} = \mathbf{v_0}t + \tfrac{1}{2}\mathbf{a}t^2", "simplify")],
        r"\mathbf{r} = \mathbf{r_0} + \mathbf{v_0}t + \tfrac{1}{2}\mathbf{a}t^2",
        quick=r"$\mathbf{r} = \mathbf{r_0} + \mathbf{v_0}t + \tfrac{1}{2}\mathbf{a}t^2$.", c=["const-a-equations"]),
    P("ca-p0", r"**Check it:** differentiating, $d\mathbf{r}/dt = \mathbf{v_0} + \mathbf{a}t$, which is the velocity equation above; and at "
               r"$t = 0$ it gives $\mathbf{r} = \mathbf{r_0}$, as it must.", c=["const-a-equations"]),
    T("ca-t1", ["Along x", "Along y"], [
        [r"$v_x = v_{0x} + a_xt$", r"$v_y = v_{0y} + a_yt$"],
        [r"$x = x_0 + v_{0x}t + \tfrac{1}{2}a_xt^2$", r"$y = y_0 + v_{0y}t + \tfrac{1}{2}a_yt^2$"],
    ], title="The same equations, component by component (Eqs. 3.33b, 3.34b)", quick="Two sets of Chapter 2 equations, one per axis, sharing the same t.",
       c=["independence"]),
    P("ca-p2", r"Look at the table: the $x$-equations contain only $x$-quantities and the $y$-equations only $y$-quantities. "
               r"==Motion in a plane is two independent one-dimensional motions along perpendicular axes, happening at the same time==. "
               r"The only thing they share is the **clock** $t$. This is the key idea behind projectile motion. The same holds in three "
               r"dimensions, with a third, independent $z$-motion.", c=["independence"]),
    L("ca-l1", [
        "Choose axes that make one acceleration component zero if you can (for a projectile: $x$ horizontal, $y$ vertical).",
        "Write the $x$-equations and the $y$-equations separately.",
        "Use the common time $t$ to link them: find $t$ from one axis, use it in the other.",
        r"Combine the answers as vectors at the end: $v = \sqrt{v_x^2 + v_y^2}$.",
    ], style="number", title="Solving any constant-acceleration problem in a plane", c=["independence"]),
    EX("ca-ex1", r"**Example 3.5** A particle starts from the origin at $t = 0$ with velocity $5.0\hat{i}$ m/s and has constant acceleration "
                 r"$(3.0\hat{i} + 2.0\hat{j})$ m/s$^2$. (a) What is its $y$-coordinate when $x = 84$ m? (b) What is its speed then?", [
        r"$\mathbf{r} = \mathbf{v_0}t + \tfrac{1}{2}\mathbf{a}t^2 = 5.0t\,\hat{i} + \tfrac{1}{2}(3.0\hat{i} + 2.0\hat{j})t^2$, so $x = 5.0t + 1.5t^2$ and $y = 1.0t^2$.",
        r"Use the $x$-motion to find the time: $5.0t + 1.5t^2 = 84$ gives $t = 6$ s (the other root is negative).",
        r"Use that time in the $y$-motion: $y = 1.0 \times 6^2 = 36$ m.",
        r"Velocity: $\mathbf{v} = (5.0 + 3.0t)\hat{i} + 2.0t\,\hat{j} = 23\hat{i} + 12\hat{j}$ m/s at $t = 6$ s, so speed $= \sqrt{23^2 + 12^2} \approx 26$ m/s.",
    ], c=["independence"]),
    L("ca-l2", [
        r"The vector equations $\mathbf{v} = \mathbf{v_0} + \mathbf{a}t$ and $\mathbf{r} = \mathbf{r_0} + \mathbf{v_0}t + \tfrac{1}{2}\mathbf{a}t^2$ "
        r"do not depend on any choice of axes; you may resolve them along any two perpendicular directions.",
        r"The **shape of the path** depends on the initial velocity as well as the acceleration: with $\mathbf{v_0}$ along (or opposite "
        r"to) $\mathbf{a}$ the path is a **straight line**; with $\mathbf{v_0}$ at an angle to $\mathbf{a}$ it is a **parabola**.",
        r"These equations need **constant** $\mathbf{a}$ (magnitude **and** direction). They do **not** apply to uniform circular "
        r"motion, where the size of $\mathbf{a}$ is constant but its direction keeps turning.",
    ], title="Points to remember", quick=r"Constant $\mathbf{a}$: straight line if $\mathbf{v_0} \parallel \mathbf{a}$, parabola otherwise; not for circular motion.",
       c=["path-shape"]),
    TOP("ca-top", "A constant force acts on a body in a direction different from its initial velocity. What is the shape of its path?",
        "It moves in a curve.",
        r"A constant force gives a constant acceleration $\mathbf{a}$. Taking $x$ along $\mathbf{a}$ and $y$ perpendicular to it, the motion "
        r"is uniform along $y$ ($y \propto t$) and uniformly accelerated along $x$ ($x$ has a $t^2$ term), so $x$ depends on $y^2$: the path "
        r"is a **parabola**. (If $\mathbf{v_0}$ were along $\mathbf{a}$, it would be a straight line.)",
        r"The topper chooses axes along and across $\mathbf{a}$, eliminates $t$, and names the exception.", c=["path-shape"]),
    CHK("ca-chk", [
        (r"A particle has initial velocity $(3\hat{i} + 4\hat{j})$ and constant acceleration $(0.4\hat{i} + 0.3\hat{j})$. Its speed after 10 s is:",
         [r"$7$", r"$8.5$", r"$7\sqrt{2}$", r"$10$"], 2, r"$\mathbf{v} = (3 + 4)\hat{i} + (4 + 3)\hat{j} = 7\hat{i} + 7\hat{j}$, speed $7\sqrt{2}$."),
        ("Motion in a plane with constant acceleration can be treated as:", ["one motion along the acceleration only",
          "two independent 1D motions along perpendicular axes, sharing the same time", "circular motion", "uniform motion"], 1,
         "The x- and y-equations are independent; only t links them."),
        ("The kinematic equations for constant acceleration do not apply to uniform circular motion because:",
         ["the speed changes", "the acceleration is zero", "the direction of the acceleration keeps changing", "the path is closed"], 2,
         "Constant acceleration needs a fixed direction too."),
    ]),
]

concepts_38 = {
    "const-a-equations": con("ca-der2", "Constant-acceleration equations", "v = v0 + a t; r = r0 + v0 t + ½ a t²."),
    "independence": con("ca-p2", "Independent motions", "x and y motions are separate 1D motions sharing t."),
    "path-shape": con("ca-l2", "Shape of the path", "Straight line if v0 ∥ a, else a parabola; not for circular motion."),
}

NOTE_38 = note("3.8", "9e38d726-2a81-42db-a7b3-85e68846175e", "Motion in a plane with constant acceleration", [
    sub("constant-acceleration", "5b1b48b7-e2a2-4a0b-967a-1f8872b8c9d2", "Equations of motion in a plane", const),
], concepts_38, [
    r"Constant $\mathbf{a}$: $\mathbf{v} = \mathbf{v_0} + \mathbf{a}t$ and $\mathbf{r} = \mathbf{r_0} + \mathbf{v_0}t + \tfrac{1}{2}\mathbf{a}t^2$.",
    r"In components: Chapter 2's equations, once for $x$ and once for $y$.",
    "The x- and y-motions are independent; only the time t links them.",
    "Find t from one axis, use it on the other, then combine the components.",
    "Path: straight line if the initial velocity is along a; otherwise a parabola.",
    "Not valid for uniform circular motion (a changes direction).",
])
