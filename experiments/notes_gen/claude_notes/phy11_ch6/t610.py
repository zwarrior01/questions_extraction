"""6.10 Kinematics of rotational motion about a fixed axis (teacher v3)."""
from build import *

TOPIC = {"id": "eff24fb5-5b86-455e-8ac4-53b42108bf9a", "number": "6.10",
         "name": "Kinematics of rotational motion about a fixed axis"}
SUB = {
    "position": ("angular-displacement-velocity-and-accele", "b35bdeb5-a9c1-446e-b325-68888ad792be",
                 "Angular Displacement, Velocity and Acceleration about a Fixed Axis"),
    "equations": ("kinematic-equations-for-constant-angular", "cf006b43-dfd4-43ef-bca5-0700406accab",
                  "Kinematic Equations for Constant Angular Acceleration"),
}

WHEEL_ANGLE = {"mode": "angle", "omega0": 0.6, "alpha": 0}
AREA_GRAPH = {"v0": 125.6637, "a": 12.5664, "t": 16, "rotation": True, "road": True, "values": True}
STORY_PRESETS = [
    {"label": "Story: accelerating", "values": {"v0": 1, "a": 0.5, "t": 4}},
    {"label": "Same wheel, steady speed", "values": {"v0": 1, "a": 0, "t": 4}},
    {"label": "Story at 2 s", "values": {"v0": 1, "a": 0.5, "t": 2}},
    {"label": "Faster increase", "values": {"v0": 1, "a": 1, "t": 4}},
]

SPOT_INITIAL_ANGLE = {"type": "spot_mistake", "label": "Spot the mistake: position or turn?", "data": {
    "title": "One line counts a position as a turn",
    "problem": r"A wheel starts at $\theta_0=1\,\mathrm{rad}$, with $\omega_0=1\,\mathrm{rad/s}$ and constant $\alpha=0.5\,\mathrm{rad/s^2}$ for $4\,\mathrm{s}$. Find its angle turned.",
    "lines": [r"$\theta=1+1(4)+\frac12(0.5)(4)^2$", r"$\theta=9\,\mathrm{rad}$", r"Angle turned $=9\,\mathrm{rad}$."],
    "wrong": 2, "why": r"The final position includes the initial $1\,\mathrm{rad}$.",
    "fix": r"$\Delta\theta=\theta-\theta_0=9-1=8\,\mathrm{rad}$ is the angle turned."
}}

position = [
    P("pos-p1", r"A mark P on a motor wheel goes round a fixed axle. At $t=0$, its angular position is $1\,\mathrm{rad}$ and it turns at $1\,\mathrm{rad\,s^{-1}}$. Take anticlockwise as positive. Keep counting the angle through complete turns: after one full turn it increases by $2\pi$ rad even though the mark points in the same direction. **Predict first:** if it keeps that speed, will the whole rigid wheel turn through a different angle from P in the next $4\,\mathrm{s}$?", c=["angular-displacement-velocity-and-accele-rigid-motion"]),
    CONTRAST("pos-ct1", "One wheel, two instants",
        {},
        [{"title": "A: start", "tone": "green", "facts": [["time", r"$t=0\,\mathrm{s}$"], ["angular position", r"$\theta_0=1\,\mathrm{rad}$"], ["angular velocity", r"$\omega_0=1\,\mathrm{rad\,s^{-1}}$"]]},
         {"title": "B: four seconds later", "tone": "blue", "facts": [["time", r"$t=4\,\mathrm{s}$"], ["angular position", r"$\theta=1+1(4)=5\,\mathrm{rad}$"], ["angle turned", r"$\Delta\theta=4\,\mathrm{rad}$"]]}],
        r"P and the whole rigid wheel turn through the same angle. One angle specifies the wheel's orientation about its fixed axle.",
        c=["angular-displacement-velocity-and-accele-rigid-motion"],
        caption="A marked point specifies the angular position of a rigid body about its fixed axis."),
    F("phy11-06-fig-6-29", "axis_rotation", WHEEL_ANGLE,
      "A marked point specifies the angular position of a rigid body about its fixed axis.",
      c=["angular-displacement-velocity-and-accele-rigid-motion"]),
    D("pos-d1", "Fixed-axis rotational motion", r"This case of motion involves only one degree of freedom, i.e., needs only one independent variable to describe the motion.",
      quick="Fixed-axis rotation needs one independent angle to specify position.", c=["angular-displacement-velocity-and-accele-rigid-motion"]),
    P("pos-p2", r"A **rigid body** keeps the distances between its particles fixed. A **fixed axis** is a turning line that stays in place. A **degree of freedom** is an independent number needed to specify position; here one angle is enough. In translation, one position coordinate describes motion along a line. **Kinematics** describes motion; **dynamics**, which studies its causes, comes later.", c=["angular-displacement-velocity-and-accele-rigid-motion"]),
    P("pos-p3", r"Choose a particle P in the {{phy11-06-fig-6-29.body|rigid body}} away from the axis. It moves on a {{phy11-06-fig-6-29.circles|circle}} in a plane parallel to the $x$–$y$ plane. The fixed {{phy11-06-fig-6-29.axes|$z$-axis}} is the axis of rotation; $x'$ is fixed in P's plane and parallel to $x$. The {{phy11-06-fig-6-29.angles|angle $\theta$}} from $x'$ to CP specifies the body's angular position; C is the circle's centre on the axis. $\theta_0$ is its value at $t=0$. The change during an interval is $\Delta\theta=\theta-\theta_0$.", c=["angular-displacement-velocity-and-accele-position"]),
    D("pos-d2", "Angular velocity", r"The angular velocity is the time rate of change of angular displacement.", latex=r"\omega=\frac{d\theta}{dt}",
      quick=r"$\omega=d\theta/dt$: angular velocity is how fast angular position changes.", c=["angular-displacement-velocity-and-accele-rates"]),
    D("pos-d3", "Angular acceleration", r"The angular acceleration, $\alpha=d\omega/dt$.", latex=r"\alpha=\frac{d\omega}{dt}",
      quick=r"$\alpha=d\omega/dt$: angular acceleration is how fast angular velocity changes.", c=["angular-displacement-velocity-and-accele-rates"]),
    P("pos-p-rate", "A rate is a change per unit time; an instantaneous rate is the rate at one instant.", c=["angular-displacement-velocity-and-accele-rates"]),
    FX("pos-f1", "Angular position, velocity and acceleration", r"\Delta\theta=\theta-\theta_0,\qquad \omega=\frac{d\theta}{dt},\qquad \alpha=\frac{d\omega}{dt}",
       r"$\Delta\theta=\theta-\theta_0$, $\omega=d\theta/dt$, and $\alpha=d\omega/dt$.",
       where=[(r"\theta,\theta_0", "angular positions at time $t$ and at $t=0$, measured from the fixed reference, in rad"),
              (r"\Delta\theta", "signed angle turned during the interval, in rad"), (r"t", "elapsed time, in s"),
              (r"\omega", "angular velocity, in rad/s; dimension $[T^{-1}]$"),
              (r"\alpha", "angular acceleration, in rad/s$^2$; dimension $[T^{-2}]$"),
              ("angle dimension", "$\\theta$ and $\\Delta\\theta$ are dimensionless ratios, dimension $[1]$; keep rad in working")],
       note=r"For a fixed axis, use a signed angular velocity: positive and negative distinguish the two senses of rotation, so this treatment does not need vector notation.",
       c=["angular-displacement-velocity-and-accele-position", "angular-displacement-velocity-and-accele-rates"]),
    P("pos-p4", r"The rate of angle tells how fast the mark turns. The rate of change of that rate tells how quickly the turning speeds up or slows down. In the constant-speed run, $\Delta\theta=1(4)=4\,\mathrm{rad}$, so $\theta=1+4=5\,\mathrm{rad}$ and $\alpha=0$. In the accelerating run, $\alpha=0.5\,\mathrm{rad\,s^{-2}}$ raises $\omega$ by $0.5\,\mathrm{rad\,s^{-1}}$ each second, from $1$ to $3\,\mathrm{rad\,s^{-1}}$ in $4\,\mathrm{s}$. Do not use the final speed for the whole interval.", c=["angular-displacement-velocity-and-accele-rates"]),
    T("pos-t1", ["Quantity", "Linear motion", "Rotation about a fixed axis"], [
        ["Position", r"$x$", r"$\theta$"], ["Change in position", r"$x-x_0$", r"$\theta-\theta_0$"],
        ["Velocity", r"$v=dx/dt$", r"$\omega=d\theta/dt$"], ["Acceleration", r"$a=dv/dt$", r"$\alpha=d\omega/dt$"],
    ], title="The linear and rotational partners", caption="Initial values are measured at $t=0$. Angle, angular velocity and angular acceleration play the roles of position, velocity and acceleration.", c=["angular-displacement-velocity-and-accele-rates"]),
    CORE(TRAP("pos-tr1", r"“$\theta=5\,\mathrm{rad}$, so the wheel turned $5\,\mathrm{rad}$.” Subtract the starting position: $\Delta\theta=5-1=4\,\mathrm{rad}$.", r"Final angular position $\theta$ is not the interval change $\Delta\theta=\theta-\theta_0$.", c=["angular-displacement-velocity-and-accele-position"])),
    CORE(TRAP("pos-tr2", r"“Zero angular acceleration means the wheel is stopped.” In the steady-speed run $\alpha=0$ while $\omega=1\,\mathrm{rad/s}$.", r"Zero $\alpha$ means angular velocity is constant; it need not be zero.", c=["angular-displacement-velocity-and-accele-rates"])),
    CORE(TIP("pos-tip1", r"Mark the reference direction and positive sense. Write $\theta_0$ and $\omega_0$ at $t=0$. Distinguish final angle from angle turned, then include units.")),
    CHK("pos-chk", [
        (r"At $t=0$ the wheel is at $1\,\mathrm{rad}$; it turns $4\,\mathrm{rad}$ in the positive direction. Its final angular position is:", [r"$4\,\mathrm{rad}$", r"$5\,\mathrm{rad}$", r"$3\,\mathrm{rad}$", r"$1\,\mathrm{rad}$"], 1, r"Add the positive change to the starting position: $\theta=1+4=5\,\mathrm{rad}$. $4$ confuses change with final position; $3$ subtracts the turn; $1$ ignores it."),
        ("A fixed-axis wheel has constant nonzero angular velocity. Which is true?", ["Its angular position is constant", "Its angular acceleration equals its angular velocity", "Its angular acceleration is zero", "Its angular velocity must be zero"], 2, r"Constant angular velocity means $\alpha=d\omega/dt=0$. Constant velocity still changes position; acceleration is the change of velocity, not the velocity itself; and zero acceleration does not mean zero velocity."),
    ], explain=("How does one angle specify a rigid body's fixed-axis motion, and what do its two time rates mean?", ["One independent angle specifies its position.", "P's angle about the centre of its circle gives the body's angle, measured from fixed $x'$.", r"$\omega=d\theta/dt$ is the rate of angular position change.", r"$\alpha=d\omega/dt$ is the rate of angular velocity change."]), c=["angular-displacement-velocity-and-accele-position", "angular-displacement-velocity-and-accele-rates"]),
]

equations = [
    P("eq-p1", r"Return to the marked motor wheel. At $t=0$, $\omega_0=1\,\mathrm{rad/s}$, and its angular acceleration stays $0.5\,\mathrm{rad/s^2}$. **Predict first:** during the fourth second, does it turn through more, less, or the same angle as during the first second?", c=["kinematic-equations-for-constant-angular-constant-alpha"]),
    D("eq-d1", "Uniform angular acceleration", r"Uniform (i.e. constant) angular acceleration means $\alpha$ stays constant throughout the interval. Initial values are the values at $t=0$.", quick=r"Use these rules only when $\alpha$ is constant throughout the interval.", c=["kinematic-equations-for-constant-angular-constant-alpha"]),
    FX("eq-f1", "Angular velocity after time $t$", r"\omega=\omega_0+\alpha t", r"$\omega=\omega_0+\alpha t$ (6.36)",
       where=[(r"\omega_0", "angular velocity at $t=0$, in rad/s"), (r"\omega", "angular velocity at time $t$, in rad/s"),
              (r"\alpha", "constant angular acceleration, in rad/s$^2$"), (r"t", "elapsed time, in s")],
       note=r"Dimensions: $[T^{-1}]=[T^{-1}]+[T^{-2}][T]$. Each second adds the same change in angular velocity.", c=["kinematic-equations-for-constant-angular-constant-alpha"]),
    P("eq-p2", r"For our wheel, $\omega=1+0.5(4)=3\,\mathrm{rad/s}$. Its angular velocity rises steadily, so its average over the run is $2\,\mathrm{rad/s}$, not the final $3\,\mathrm{rad/s}$.", c=["kinematic-equations-for-constant-angular-constant-alpha"]),
    FX("eq-f2", "Angular position after time $t$", r"\theta=\theta_0+\omega_0t+\frac12\alpha t^2", r"$\theta=\theta_0+\omega_0t+\frac12\alpha t^2$ (6.37)",
       where=[(r"\theta_0", "initial angular position at $t=0$, in rad"), (r"\theta", "angular position at time $t$, in rad"),
              (r"\theta-\theta_0=\Delta\theta", "signed angle turned during the interval, in rad"),
              (r"\omega_0,\alpha,t", "initial angular velocity, constant angular acceleration and elapsed time, in rad/s, rad/s$^2$ and s")],
       note=r"Dimensions: each term is an angle, $[1]$. The initial-speed part gives a rectangle under the $\omega$–$t$ line; the steady increase adds a triangle.", c=["kinematic-equations-for-constant-angular-angle"]),
    P("eq-p3", r"Over $4\,\mathrm{s}$, $\Delta\theta=1(4)+\frac12(0.5)(4)^2=4+4=8\,\mathrm{rad}$, and the final position is $\theta=1+8=9\,\mathrm{rad}$. The $8\,\mathrm{rad}$ turned is $8/(2\pi)=4/\pi\approx1.273$ revolutions. During the first second it turns $1(1)+\frac12(0.5)(1)^2=1.25\,\mathrm{rad}$. During the first three seconds it turns $1(3)+\frac12(0.5)(3)^2=5.25\,\mathrm{rad}$, so the fourth second adds $8-5.25=2.75\,\mathrm{rad}$. It turns farther then because its speed has risen.", c=["kinematic-equations-for-constant-angular-angle"]),
    FX("eq-f3", "Angular velocity without time", r"\omega^2=\omega_0^2+2\alpha(\theta-\theta_0)", r"$\omega^2=\omega_0^2+2\alpha(\theta-\theta_0)$ (6.38)",
       where=[(r"\omega,\omega_0", "final and initial angular velocities, in rad/s"), (r"\alpha", "constant angular acceleration, in rad/s$^2$"), (r"\theta-\theta_0", "signed angular displacement, in rad")],
       note=r"Use it when time is absent. It follows by combining (6.36) and (6.37) to remove $t$. Dimensions on each side are $[T^{-2}]$.", c=["kinematic-equations-for-constant-angular-angle"]),
    P("eq-p4", r"For the same run, $\omega^2=1^2+2(0.5)(8)=9\,\mathrm{rad^2/s^2}$, so $\omega=+\sqrt9=3\,\mathrm{rad/s}$ in the stated positive direction. Squaring alone cannot choose a direction.", c=["kinematic-equations-for-constant-angular-angle"]),
    T("eq-t1", ["Quantity", "Linear motion, constant $a$", r"Rotation, constant $\alpha$"], [
        ["Velocity", r"$v=v_0+at$", r"$\omega=\omega_0+\alpha t$"],
        ["Position", r"$x=x_0+v_0t+\frac12at^2$", r"$\theta=\theta_0+\omega_0t+\frac12\alpha t^2$"],
        ["Velocity without time", r"$v^2=v_0^2+2a(x-x_0)$", r"$\omega^2=\omega_0^2+2\alpha(\theta-\theta_0)$"],
    ], title="The three matching rules", caption=r"$x,x_0$ are final and initial linear positions; $v,v_0$ are final and initial linear velocities; $a$ is constant linear acceleration. Initial values are at $t=0$. The form $v^2=v_0^2+2ax$ uses $x$ for displacement from the start, or takes $x_0=0$.", c=["kinematic-equations-for-constant-angular-linear-analogy"]),
    P("eq-p5", r"Tap a preset and compare angle turned and final angular velocity: accelerating, $8\,\mathrm{rad}$ and $3\,\mathrm{rad/s}$; steady, $4\,\mathrm{rad}$ and $1\,\mathrm{rad/s}$; accelerating at $2\,\mathrm{s}$, $3\,\mathrm{rad}$ and $2\,\mathrm{rad/s}$; faster increase, $12\,\mathrm{rad}$ and $5\,\mathrm{rad/s}$. Read the controls $v_0$ and $a$ as $\omega_0$ in $\mathrm{rad/s}$ and $\alpha$ in $\mathrm{rad/s^2}$.", c=["kinematic-equations-for-constant-angular-angle"]),
    {"id": "eq-area-lab", "type": "figure", "level": "core", "fig_id": "phy11-06-extra-omega-t-graph", "tool": "vt_area", "params": AREA_GRAPH,
     "caption": "Tap a preset first, then use the sliders to compare the angle turned and the final angular velocity.",
     "presets": STORY_PRESETS, "cards": True, "concepts": ["kinematic-equations-for-constant-angular-angle"]},
    P("eq-p6", r"In the accelerating story, the {{phy11-06-extra-omega-t-graph.road|wheel}} turns as the {{phy11-06-extra-omega-t-graph.line|velocity–time line}} rises. The {{phy11-06-extra-omega-t-graph.rise|velocity rise $\alpha t$}} creates the {{phy11-06-extra-omega-t-graph.triangle|extra angle $\frac12\alpha t^2$}}; the {{phy11-06-extra-omega-t-graph.rectangle|initial-speed contribution $\omega_0t$}} is there even if $\alpha=0$. Together they give $\Delta\theta$, without including $\theta_0$.", c=["kinematic-equations-for-constant-angular-angle"]),
    CARDS("eq-cards", "Two routes to the story wheel's final speed", [
        {"title": "With time", "tone": "blue", "latex": [r"\omega=\omega_0+\alpha t", r"=1+0.5(4)", r"=3\ \mathrm{rad\,s^{-1}}"], "result": r"$3\,\mathrm{rad/s}$"},
        {"title": "With angle turned", "tone": "green", "latex": [r"\omega^2=\omega_0^2+2\alpha\Delta\theta", r"=1^2+2(0.5)(8)=9", r"\omega=+\sqrt9"], "result": r"$3\,\mathrm{rad/s}$"}],
        caption="Choose the equation whose known quantities match the question; choose the sign from the stated direction.", c=["kinematic-equations-for-constant-angular-angle"]),
    DER("eq-ex610", "Example 6.10: Obtain Eq. (6.36) from first principles",
        r"**Which rule?** Use $\alpha=d\omega/dt$, integrate because $\alpha$ is constant, and apply the initial condition. First principles means starting from a defining relation.",
        [(r"\frac{d\omega}{dt}=\alpha=\text{constant}", "definition of angular acceleration and the uniform-acceleration condition"),
         (r"\omega=\int\alpha\,dt+c=\alpha t+c", "integrate the constant rate; integration adds up the changes in angular velocity"),
         (r"t=0,\quad \omega=\omega_0\quad\Rightarrow\quad c=\omega_0", "use the initial condition"),
         (r"t=0:\ \omega=\omega_0;\qquad \frac{d\omega}{dt}=\alpha", "check the initial value and differentiate to recover the constant angular acceleration")],
        r"\omega=\omega_0+\alpha t",
        r"Integrate constant $\alpha$ and use $\omega(0)=\omega_0$.",
        c=["kinematic-equations-for-constant-angular-constant-alpha"]),
    DER("eq-der2", "Derive the angle and velocity relation", r"$\omega=\omega_0+\alpha t$ and $\theta(0)=\theta_0$",
        [(r"\frac{d\theta}{dt}=\omega_0+\alpha t", "definition of angular velocity and Eq. (6.36)"),
         (r"\theta=\omega_0t+\frac12\alpha t^2+C", "integrate with respect to time"),
         (r"C=\theta_0", "put $t=0$ and use the initial position"),
         (r"\theta=\theta_0+\omega_0t+\frac12\alpha t^2", "substitute the integration constant; this is Eq. (6.37)"),
         (r"2\alpha\Delta\theta=2\alpha\omega_0t+\alpha^2t^2", r"multiply the displacement form of Eq. (6.37) by $2\alpha$"),
         (r"2\alpha\Delta\theta=(\omega_0+\alpha t)^2-\omega_0^2", "expand the square on the right"),
         (r"\omega^2=\omega_0^2+2\alpha\Delta\theta", "substitute Eq. (6.36); this gives Eq. (6.38)"),
         (r"t=0:\ \theta=\theta_0,\quad \omega^2=\omega_0^2;\qquad \alpha=0:\ \omega^2=\omega_0^2",
          "check both limiting cases; the squared relation gives equality of squares, not a sign")],
        r"\theta=\theta_0+\omega_0t+\frac12\alpha t^2,\qquad \omega^2=\omega_0^2+2\alpha(\theta-\theta_0)",
        r"At $t=0$, $\theta=\theta_0$ and $\omega^2=\omega_0^2$; at $\alpha=0$, $\omega^2=\omega_0^2$.",
        c=["kinematic-equations-for-constant-angular-angle"]),
    SEE(EX("eq-ex611", r"(Example 6.11) rpm means revolutions per minute; one revolution is one complete turn, or $2\pi$ rad. A motor wheel increases its angular speed uniformly from $1200\,\mathrm{rpm}$ to $3120\,\mathrm{rpm}$ in $16\,\mathrm{s}$. Find its angular acceleration and the revolutions made.", [
        r"**Which rule?** Uniform angular acceleration: first use $\omega=\omega_0+\alpha t$, then $\Delta\theta=\omega_0t+\frac12\alpha t^2$.",
        r"Convert the initial speed: $1200/60=20\,\mathrm{rev/s}$, so $\omega_0=20(2\pi)=40\pi\,\mathrm{rad/s}$.",
        r"Convert the final speed: $3120/60=52\,\mathrm{rev/s}$, so $\omega=52(2\pi)=104\pi\,\mathrm{rad/s}$.",
        r"$\alpha=(104\pi-40\pi)/16=64\pi/16=4\pi\,\mathrm{rad/s^2}$. The positive value agrees with the wheel speeding up.",
        r"$\Delta\theta=(40\pi)(16)+\frac12(4\pi)(16)^2=640\pi+512\pi=1152\pi\,\mathrm{rad}$.",
        r"Revolutions $=1152\pi/(2\pi)=576$. Check independently: mean speed $=(20+52)/2=36\,\mathrm{rev/s}$; $36(16)=576$ revolutions."], c=["kinematic-equations-for-constant-angular-example"]), SPOT_INITIAL_ANGLE),
    CORE(TRAP("eq-tr1", r"“$\omega=\omega_0+\alpha t$ works for any changing acceleration.” This form assumes constant $\alpha$ over the interval.", r"Use the constant-angular-acceleration equations only when $\alpha$ stays constant.", c=["kinematic-equations-for-constant-angular-constant-alpha"])),
    CORE(TRAP("eq-tr2", r"“$\theta=\omega_0t+\frac12\alpha t^2$ even when $\theta_0=1$.” That expression gives the change, $8\,\mathrm{rad}$; add $\theta_0$ to get final position $9\,\mathrm{rad}$.", r"The right side without $\theta_0$ is $\Delta\theta$, not final $\theta$.", c=["kinematic-equations-for-constant-angular-angle"])),
    CORE(TRAP("eq-tr3", r"“$1152\pi\,\mathrm{rad}$ means $1152\pi$ revolutions.” One revolution is $2\pi$ rad, so divide by $2\pi$: $576$ revolutions.", r"Convert radians to revolutions by dividing by $2\pi$.", c=["kinematic-equations-for-constant-angular-example"])),
    CORE(TIP("eq-tip1", r"Write the knowns, unknowns and time interval; check that $\alpha$ is constant. Convert rpm to rad/s by multiplying by $2\pi/60$. Choose the rule that removes the unwanted quantity. Use $\theta-\theta_0$ for angle turned; divide radians by $2\pi$ for revolutions. Check units and a limiting case.")),
    CHK("eq-chk", [
        (r"For the story wheel, $\theta_0=1\,\mathrm{rad}$, $\omega_0=1\,\mathrm{rad/s}$, $\alpha=0.5\,\mathrm{rad/s^2}$ and $t=4\,\mathrm{s}$. What is its final angular position?", [r"$8\,\mathrm{rad}$", r"$12\,\mathrm{rad}$", r"$5\,\mathrm{rad}$", r"$9\,\mathrm{rad}$"], 3, r"$\Delta\theta=1(4)+\frac12(0.5)(4)^2=8\,\mathrm{rad}$, then $\theta=\theta_0+\Delta\theta=9\,\mathrm{rad}$. $8$ omits the initial position; $12$ uses final speed for the whole interval and omits it; $5$ ignores acceleration."),
        (r"The wheel starts at $1\,\mathrm{rad/s}$ and accelerates uniformly at $0.5\,\mathrm{rad/s^2}$ through $8\,\mathrm{rad}$ in the positive direction. Its final angular velocity is:", [r"$9\,\mathrm{rad/s}$", r"$3\,\mathrm{rad/s}$", r"$2\,\mathrm{rad/s}$", r"$\sqrt8\,\mathrm{rad/s}$"], 1, r"$\omega^2=1^2+2(0.5)(8)=9$, so the positive-direction answer is $3\,\mathrm{rad/s}$. $9$ forgets the square root; $2$ adds acceleration to the initial velocity without using displacement; $\sqrt8$ drops $\omega_0^2$."),
    ], explain=(r"Why does the angle-turned equation have both $\omega_0t$ and $\frac12\alpha t^2$, and how do you obtain final angular position?", [r"Constant acceleration makes the $\omega$–$t$ line straight.", r"The rectangle contributes $\omega_0t$; the triangle contributes $\frac12\alpha t^2$.", r"Their sum is the angle turned, $\Delta\theta$.", r"Add $\theta_0$ to obtain final angular position $\theta$."]), c=["kinematic-equations-for-constant-angular-angle", "kinematic-equations-for-constant-angular-constant-alpha"]),
]

CONCEPTS = {
    "angular-displacement-velocity-and-accele-rigid-motion": con("pos-d1", "One angle specifies fixed-axis position", "A marked point off the axle specifies the wheel’s orientation; all points off the axle turn through the same angle in the same time."),
    "angular-displacement-velocity-and-accele-position": con("pos-f1", "Angular position and angle turned", r"Subtract the initial position: $\Delta\theta=\theta-\theta_0$."),
    "angular-displacement-velocity-and-accele-rates": con("pos-f1", "Angular rates", r"$\omega=d\theta/dt$ and $\alpha=d\omega/dt$."),
    "kinematic-equations-for-constant-angular-constant-alpha": con("eq-f1", "Constant angular acceleration", "These equations require angular acceleration to stay constant throughout the interval."),
    "kinematic-equations-for-constant-angular-angle": con("eq-f2", "Angle turned under constant acceleration", r"$\Delta\theta=\omega_0t+\frac12\alpha t^2$; add $\theta_0$ for final position."),
    "kinematic-equations-for-constant-angular-linear-analogy": con("eq-t1", "Linear and rotational kinematics", "Pair position with angle, velocity with angular velocity, and acceleration with angular acceleration."),
    "kinematic-equations-for-constant-angular-example": con("eq-ex611", "rpm and revolutions", r"Convert rpm to rad/s, then divide angular displacement by $2\pi$ for revolutions."),
}

RECAP = [
    r"A fixed-axis rigid body's position needs one angle measured from a fixed reference; all its particles turn through the same angle.",
    r"$\Delta\theta=\theta-\theta_0$, $\omega=d\theta/dt$, and $\alpha=d\omega/dt$.",
    r"For constant $\alpha$: $\omega=\omega_0+\alpha t$; $\theta=\theta_0+\omega_0t+\frac12\alpha t^2$.",
    r"Without time: $\omega^2=\omega_0^2+2\alpha(\theta-\theta_0)$. Initial values refer to $t=0$.",
    r"One revolution is $2\pi$ rad. Example 6.11 gives $\alpha=4\pi\,\mathrm{rad/s^2}$ and $576$ revolutions in $16\,\mathrm{s}$.",
]

order = ["position", "equations"]
blocks = {"position": position, "equations": equations}
NOTE = note("6.10", TOPIC["id"], TOPIC["name"], [sub(*SUB[k], blocks[k]) for k in order], CONCEPTS, RECAP)
NOTE["author"] = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
