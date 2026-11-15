"""6.6 Angular velocity and its relation with linear velocity (v3 teacher note)."""
from build import *

TOPIC = {"id": "3df37cf4-9665-4acc-b150-a18032b02dbf", "number": "6.6",
         "name": "Angular velocity and its relation with linear velocity"}
SUB = {
    "relation": ("relation-between-linear-and-angular-velo", "a567c967-eb78-44a4-a91d-6a71d2e37185",
                 "Relation between Linear and Angular Velocity (v = w x r)"),
    "pure": ("pure-rotation-characterisation", "60ddcb47-27f4-404c-b4a2-b69f9d36cd23",
             "Pure rotation characterisation"),
    "vector": ("angular-velocity-as-a-vector", "0e4113e8-8d69-4b3c-8b42-1d16c91aa246",
               "Angular velocity as a vector"),
    "acceleration": ("6-6-1-angular-acceleration", "9334e9fa-c164-42ce-9821-8e7e94987c4e",
                     "6.6.1 Angular acceleration"),
}

# One turntable story throughout: viewed from above it turns anticlockwise at 2 rad/s.
# The painted dots A and B are 0.2 m and 0.4 m from the fixed vertical axis through C.
OMEGA = 2
R_A, R_B = 0.2, 0.4

FADED_A = {"type": "faded", "label": "Your turn: dot A", "data": {
    "title": "Find the speed of dot A",
    "problem": r"At $2\ \mathrm{rad\,s^{-1}}$, find the linear speed of dot A, which is $0.2\ \mathrm m$ from the axis.",
    "steps": [
        {"show": r"$\omega=2\ \mathrm{rad\,s^{-1}}$, $r_\perp=0.2\ \mathrm m$", "say": "The radius is the shortest distance to the axis."},
        {"show": r"$v=\omega r_\perp$", "say": "Use angular speed times perpendicular distance.",
         "ask": {"prompt": r"Which distance is $r_\perp$ for dot A?",
                 "choices": ["$0.2$ m, perpendicular to the axis", "$0.4$ m, dot B's radius",
                             "the distance travelled in one second", "$0$ m"], "answer": 0,
                 "why": ["", "That is dot B's radius, not A's.",
                         "Distance travelled is an output, not the radius.", "A is away from the axis."]}},
        {"show": r"$v_A=2\times0.2=0.4\ \mathrm{m\,s^{-1}}$", "say": "Multiply angular speed by A's radius.",
         "ask": {"prompt": r"What is $v_A$?", "choices": [r"$0.2\ \mathrm{m\,s^{-1}}$", r"$0.4\ \mathrm{m\,s^{-1}}$",
                                                               r"$2.2\ \mathrm{m\,s^{-1}}$", r"$10\ \mathrm{m\,s^{-1}}$"],
                 "answer": 1,
                 "why": [r"That omits multiplication by $\omega$.", "", "That adds unlike quantities.",
                         "That divides instead of multiplying."]}},
    ], "result": r"$v_A=0.4\ \mathrm{m\,s^{-1}}$"}}

SPOT_ORDER = {"type": "spot_mistake", "label": "Which order?", "data": {
    "title": "One cross product is reversed",
    "problem": r"Dot B is at $+x$. The table turns anticlockwise from above at $2\hat{\mathbf k}\ \mathrm{rad\,s^{-1}}$.",
    "lines": [r"Use $\mathbf v=\mathbf r\times\boldsymbol\omega$.",
              r"$\mathbf v=(0.4\hat{\mathbf i})\times(2\hat{\mathbf k})$.",
              r"$\mathbf v=-0.8\hat{\mathbf j}\ \mathrm{m\,s^{-1}}$."],
    "wrong": 0,
    "why": r"The velocity law is $\mathbf v=\boldsymbol\omega\times\mathbf r$. Reversing the order reverses the direction.",
    "fix": r"$(2\hat{\mathbf k})\times(0.4\hat{\mathbf i})=+0.8\hat{\mathbf j}\ \mathrm{m\,s^{-1}}$, tangent in the anticlockwise direction."}}

FADED_SLOW = {"type": "faded", "label": "Your turn: slowing down", "data": {
    "title": "Signed angular acceleration while slowing",
    "problem": r"The turntable slows uniformly from $+2\ \mathrm{rad\,s^{-1}}$ to rest in $2\ \mathrm s$. Find its signed angular acceleration.",
    "steps": [
        {"show": r"$\omega_i=+2\ \mathrm{rad\,s^{-1}}$, $\omega_f=0$, $\Delta t=2\ \mathrm s$",
         "say": "Take up the axis as positive and list the initial and final angular velocities."},
        {"show": r"$\Delta\omega=\omega_f-\omega_i=0-2=-2\ \mathrm{rad\,s^{-1}}$",
         "say": "Subtract the initial value from the final value.",
         "ask": {"prompt": r"What is $\Delta\omega$?", "choices": [r"$-2\ \mathrm{rad\,s^{-1}}$",
                                                                  r"$+2\ \mathrm{rad\,s^{-1}}$",
                                                                  r"$0\ \mathrm{rad\,s^{-1}}$",
                                                                  r"$+4\ \mathrm{rad\,s^{-1}}$"], "answer": 0,
                 "why": ["", "This reverses the subtraction.", "The angular velocity changed.",
                         "This adds initial and final values."]}},
        {"show": r"$\alpha=\dfrac{-2}{2}=-1\ \mathrm{rad\,s^{-2}}$", "say": "Divide the change by the elapsed time.",
         "ask": {"prompt": r"What is $\alpha$?", "choices": [r"$+1\ \mathrm{rad\,s^{-2}}$",
                                                                  r"$-1\ \mathrm{rad\,s^{-2}}$",
                                                                  r"$-4\ \mathrm{rad\,s^{-2}}$",
                                                                  r"$0\ \mathrm{rad\,s^{-2}}$"], "answer": 1,
                 "why": ["This drops the negative sign.", "", "This multiplies by time.",
                         "Slowing means angular velocity changes."]}},
    ], "result": r"$\alpha=-1\ \mathrm{rad\,s^{-2}}$"}}

relation = [
    P("rv-p1", r"A painted dot on a turning table moves around its centre. **Predict first:** at one instant, does its velocity point towards the centre, or along the edge of its circular path? The {{phy11-06-fig-6-16.body|rigid body}} turns about the fixed {{phy11-06-fig-6-16.axes|$z$-axis}}. Rigid means the distances between its points stay fixed. A {{phy11-06-fig-6-16.points|particle $P$}} describes a {{phy11-06-fig-6-16.circles|circle centred at $C$}} in a plane perpendicular to the axis. The radius $CP$ is the shortest distance from the axis. The {{phy11-06-fig-6-16.velocity|linear velocity $\mathbf v$}} is tangent to the circle: it points along the path at that instant. Instantaneous means at one instant. After time $\Delta t$, the particle is at $P'$; the angle $\angle PCP'$ is the angular displacement $\Delta\theta$.", c=["relation-between-linear-and-angular-velo-circle"]),
    F("phy11-06-fig-6-16", "axis_rotation", {"mode": "particle"},
      r"Follow $P$ to $P'$ and compare the angle turned with the tangent velocity.", c=["relation-between-linear-and-angular-velo-circle"]),
    D("rv-d1", "Instantaneous angular velocity", r"The average angular velocity of the particle over the interval $\Delta t$ is $\Delta\theta/\Delta t$. As $\Delta t$ tends to zero, the ratio $\Delta\theta/\Delta t$ approaches a limit which is the instantaneous angular velocity $d\theta/dt$ of the particle at the position $P$. We denote the instantaneous angular velocity by $\omega$ (the Greek letter omega).",
      latex=r"\omega_{\rm av}=\frac{\Delta\theta}{\Delta t},\qquad \omega=\lim_{\Delta t\to0}\frac{\Delta\theta}{\Delta t}=\frac{d\theta}{dt}",
      quick="Instantaneous angular velocity is the limit of angle turned divided by time.", c=["relation-between-linear-and-angular-velo-speed"]),
    FX("rv-f1", "Linear speed in fixed-axis rotation", r"v_i=\omega r_i\quad(i=1,\ldots,n)",
       r"$v_i=\omega r_i$", where=[(r"\Delta\theta", "angular displacement in radians"),
           (r"\Delta t", "time interval in seconds"), (r"\omega_{\rm av}", r"average angular velocity over $\Delta t$"),
           (r"\omega", "instantaneous angular speed, in radians per second"),
           (r"v_i", "instantaneous linear speed of particle $i$, in metres per second"),
           (r"r_i", "perpendicular distance of particle $i$ from the fixed axis, in metres"),
           (r"i=1,\ldots,n", "particle index; $n$ is the total number of particles")],
       note=r"$\omega$: rad s$^{-1}$, dimensions $[T^{-1}]$; $v_i$: m s$^{-1}$, dimensions $[LT^{-1}]$; $r_i$: m. Here $r_i$ is a scalar distance. Later $\mathbf r$ is a position vector.", c=["relation-between-linear-and-angular-velo-speed"]),
    P("rv-p2", r"One radian is the angle that cuts off an arc equal in length to the radius. A longer radius sweeps a longer arc for the same angle: $s=r_\perp\theta$. Divide by the same time and take the instantaneous limit; this gives $v=\omega r_\perp$. On our turntable at $2\ \mathrm{rad\,s^{-1}}$, dot A at $0.2\ \mathrm m$ has $v_A=2(0.2)=0.4\ \mathrm{m\,s^{-1}}$, while dot B at $0.4\ \mathrm m$ has $v_B=2(0.4)=0.8\ \mathrm{m\,s^{-1}}$. In $0.5\ \mathrm s$, both turn $\Delta\theta=2(0.5)=1\ \mathrm{rad}$; A sweeps $s_A=0.2(1)=0.2\ \mathrm m$ and B sweeps $s_B=0.4(1)=0.4\ \mathrm m$. Point C is on the fixed axis, so $r_\perp=0$ and $v_C=0$.", c=["relation-between-linear-and-angular-velo-speed"]),
    CARDS("rv-cards", "Same angular speed, different radius", [
        {"title": r"Dot A: radius $r_A=0.2\ \mathrm m$", "tone": "green",
         "latex": [r"v_A=\omega r_A", r"=2\times0.2"], "result": r"$0.4\ \mathrm{m\,s^{-1}}$"},
        {"title": r"Dot B: radius $r_B=0.4\ \mathrm m$", "tone": "blue",
         "latex": [r"v_B=\omega r_B", r"=2\times0.4"], "result": r"$0.8\ \mathrm{m\,s^{-1}}$"}],
        caption="Twice the radius gives twice the linear speed at the same instant.", c=["relation-between-linear-and-angular-velo-speed"]),
    L("rv-l1", [r"$C$ is on the axis, and $CP$ is perpendicular to it.",
                 r"$P$ traces a circle in a plane perpendicular to the axis.",
                 r"The instantaneous velocity is tangent to that circle.",
                 r"$r_\perp=0$ on the fixed axis, so the linear speed there is zero."],
      title="How to read the motion", c=["relation-between-linear-and-angular-velo-circle"]),
    CORE(TRAP("rv-tr1", r"**The outer dot does not have greater angular speed.** A and B sweep the same angle in the same time. B covers twice the arc because it is twice as far from the axis, so B has twice the linear speed.",
              r"Same $\omega$; linear speed $v$ depends on distance from the axis.", c=["relation-between-linear-and-angular-velo-speed"])),
    SEE(EX("rv-ex1", r"On the turntable, find the linear speed of dot B, $0.4\ \mathrm m$ from the axis, when $\omega=2\ \mathrm{rad\,s^{-1}}$.",
           [r"**Which rule?** Use $v=\omega r_\perp$ and the shortest distance to the axis.",
            r"$r_\perp=0.4\ \mathrm m$, so $v=2\times0.4=0.8\ \mathrm{m\,s^{-1}}$.",
            r"Check: $\mathrm{rad\,s^{-1}}\times\mathrm m$ gives $\mathrm{m\,s^{-1}}$; at zero radius the speed would be zero."], c=["relation-between-linear-and-angular-velo-speed"]), FADED_A),
    TIP("rv-tip", r"For a speed question, measure each point's shortest distance from the axis, then use $v=\omega r_\perp$. Check that a point on the axis has zero speed."),
    CHK("rv-chk", [
        (r"A and B are $0.2\ \mathrm m$ and $0.4\ \mathrm m$ from the axis. If B moves at $0.8\ \mathrm{m\,s^{-1}}$, A moves at:",
         [r"$0.8\ \mathrm{m\,s^{-1}}$", r"$0.4\ \mathrm{m\,s^{-1}}$", r"$1.6\ \mathrm{m\,s^{-1}}$", r"$0$"], 1,
         r"For the steady $0.5\,\mathrm s$ interval, $\omega_A=\omega_B=\omega_{\rm body}=\Delta\theta/\Delta t=1/0.5=2\,\mathrm{rad\,s^{-1}}$. Their radii affect linear speeds, not angular speeds."),
        ("A particle on the fixed axis has what linear speed?", ["the same as B", r"$2\ \mathrm{m\,s^{-1}}$", "zero", "cannot be found without its mass"], 2,
         r"On the axis $r_\perp=0$, so $v=0$. Equal angular velocity does not mean equal linear speed; $2\ \mathrm{rad\,s^{-1}}$ is an angular speed, and mass is irrelevant.")
    ], explain=("Why is a particle's velocity tangent, and why does its speed increase with radius?",
                ["Its path is a circle centred on the axis.", "Instantaneous velocity points along the tangent.",
                 "All points of the rigid body share the same angular speed.", r"$s=r_\perp\theta$ gives $v=\omega r_\perp$."]),
       c=["relation-between-linear-and-angular-velo-circle", "relation-between-linear-and-angular-velo-speed"]),
]

pure_rotation_figure = {"tool": "panels", "fig_id": "motion-contrast", "params": {"columns": 2, "panels": [
    {"tool": "rotating_objects", "params": {"kind": "disc", "sense": "acw"}, "caption": "Turning"},
    {"tool": "rigid_motion", "params": {"mode": "path", "rotate": False}, "caption": "Sliding without turning"}]}}

pure = [
    P("pr-p1", r"Paint A and B on one spoke of our rigid turntable. **Predict first:** when the table turns, does the spoke bend because B travels farther? No. A and B turn together through the same angle; B's longer path does not change their separation.", c=["pure-rotation-characterisation-rigid"]),
    D("pr-d1", "Pure rotation", r"We have characterised pure translation of a body by all parts of the body having the same velocity at any instant of time. In pure translation the body moves without turning. Similarly, we may characterise pure rotation by all parts of the body having the same angular velocity at any instant of time.",
      quick="Translation shares linear velocity; rotation shares angular velocity.", c=["pure-rotation-characterisation-rigid"]),
    CONTRAST("pr-ct1", "Turning and sliding", pure_rotation_figure,
        [{"title": "Turning", "tone": "red", "facts": [
            ["angular motion", r"A and B each turn $1\ \mathrm{rad}$ in $0.5\ \mathrm s$: $\omega=2\ \mathrm{rad\,s^{-1}}$"],
            ["linear speeds", r"$v_A=0.4\ \mathrm{m\,s^{-1}}$; $v_B=0.8\ \mathrm{m\,s^{-1}}$"]] },
         {"title": "Sliding without turning", "tone": "blue", "facts": [
            ["linear motion", r"For a separate $0.8\ \mathrm{m\,s^{-1}}$ slide, A and B each have $\mathbf v=0.8\ \mathrm{m\,s^{-1}}$ in the same direction"]]}],
        "Equal angular velocity describes the turning; equal linear velocity describes the sliding.", c=["pure-rotation-characterisation-rigid", "pure-rotation-characterisation-translation"]),
    P("pr-p2", r"During the turn, {{motion-contrast-a.body|the turning disc}} keeps its shape. In the separate slide, the {{motion-contrast-b.body|body carried without turning}} follows {{motion-contrast-b.path|a path}} while its orientation stays fixed. The fixed-axis circular paths in our turntable are the particle-by-particle description of the same rotation.", c=["pure-rotation-characterisation-rigid", "pure-rotation-characterisation-translation"]),
    FX("pr-f1", "Common angular velocity in pure rotation", r"\text{For the steady }0.5\,\mathrm s\text{ interval, }\omega_A=\omega_B=\omega_{\rm body}=\Delta\theta/\Delta t=1/0.5=2\,\mathrm{rad\,s^{-1}}",
       r"$\omega_A=\omega_B=\omega_{\rm body}$", where=[(r"\omega_A,\omega_B", "angular velocities of marked points A and B"),
           (r"\Delta\theta", "common angle turned in radians"), (r"\Delta t", "common time in seconds"),
           (r"v_A,v_B", "linear speeds of A and B")],
       note=r"Angular velocity is in rad s$^{-1}$ with dimensions $[T^{-1}]$; linear speed is in m s$^{-1}$ with dimensions $[LT^{-1}]$. A rigid spoke keeps the points at fixed separations, so they turn through equal angles in equal times.", c=["pure-rotation-characterisation-rigid"]),
    T("pr-t1", ["Motion", "What is the same at an instant", "What can differ"], [
        ["Pure translation", "Linear velocity (size and direction)", "Positions"],
        ["Fixed-axis pure rotation", "Angular velocity", "Radii and linear velocities"]],
      title="What rigid-body motion shares", caption="In fixed-axis rotation the point paths are circles in planes perpendicular to the axis, with centres on it.", c=["pure-rotation-characterisation-rigid", "pure-rotation-characterisation-translation"]),
    CORE(TRAP("pr-tr1", r"**Same angular velocity does not mean same linear velocity.** A and B both have $\omega=2\ \mathrm{rad\,s^{-1}}$, but their speeds are $0.4$ and $0.8\ \mathrm{m\,s^{-1}}$. Linear-velocity direction also depends on where the point is on the table.",
              r"Equal angular velocity does not imply equal linear velocity.", c=["pure-rotation-characterisation-rigid"])),
    TIP("pr-tip", r"First decide whether the body slides without turning or rotates about a fixed axis. For rotation compare angles in the same time, then use each point's own radius for its linear speed."),
    CHK("pr-chk", [
        (r"A rigid turntable turns steadily through $1\,\mathrm{rad}$ in $0.5\,\mathrm s$. What are the angular speeds of A and B?",
         [r"$1$ and $2\ \mathrm{rad\,s^{-1}}$", r"$2$ and $4\ \mathrm{rad\,s^{-1}}$", r"$2$ and $2\ \mathrm{rad\,s^{-1}}$", r"$0.4$ and $0.8\ \mathrm{rad\,s^{-1}}$"], 2,
         r"Both points share $\omega=\Delta\theta/\Delta t=1/0.5=2\ \mathrm{rad\,s^{-1}}$. Their radii affect linear speeds, not angular speeds."),
        ("In pure translation of a rigid table, which statement must hold at an instant?",
         ["All points have the same linear velocity", "All points have the same position",
          "Points farther from the centre move twice as fast", "The centre is stationary"], 0,
         "In pure translation all points have the same linear velocity. Distinct points need not have the same position; radius-dependent speed belongs to rotation; the centre need not be stationary.")
    ], explain=("Contrast pure translation and fixed-axis pure rotation using the marked table.",
                ["All points share linear velocity in translation.", "All points share angular velocity in rotation.",
                 "In rotation, linear speeds depend on distance from the axis.",
                 "Paths are circles centred on the axis in perpendicular planes."]), c=["pure-rotation-characterisation-rigid", "pure-rotation-characterisation-translation"]),
]

vector = [
    P("av-p1", r"Look down at our turntable turning anticlockwise. **Predict first:** if it reverses to clockwise at the same speed, what happens to the direction of angular velocity? At $2\ \mathrm{rad\,s^{-1}}$, anticlockwise rotation gives angular velocity up towards you; clockwise rotation gives it down away from you.", c=["angular-velocity-as-a-vector-direction"]),
    D("av-d1", "Angular velocity as a vector", r"For rotation about a fixed axis, the angular velocity vector lies along the axis of rotation, and points out in the direction in which a right handed screw would advance, if the head of the screw is rotated with the body. A vector has both magnitude (size) and direction.",
      latex=r"\boldsymbol\omega=\omega\hat{\mathbf z}\quad\text{(anticlockwise viewed from }+z\text{)}",
      quick=r"$\boldsymbol\omega$ lies along the axis in the right-handed screw's advance direction.", c=["angular-velocity-as-a-vector-direction"]),
    P("av-p2", r"{{phy11-06-fig-6-17a-a.body|The anticlockwise disc}} has angular velocity towards you; {{phy11-06-fig-6-17a-b.body|the clockwise disc}} has angular velocity away from you. A right-handed screw advances as its head turns; reverse the turning and its advance reverses. Angular velocity is accepted as a vector here; its magnitude is $\omega=d\theta/dt$.", c=["angular-velocity-as-a-vector-direction"]),
    F("phy11-06-fig-6-17a", "panels", {"columns": 2, "panels": [
        {"tool": "rotating_objects", "params": {"kind": "disc", "sense": "acw"}},
        {"tool": "rotating_objects", "params": {"kind": "disc", "sense": "cw"}}]},
      "Compare both directions as viewed from the same side.", c=["angular-velocity-as-a-vector-direction"]),
    P("av-p3", r"Choose origin $O$ on the {{phy11-06-fig-6-17b.axes|fixed axis}}. The {{phy11-06-fig-6-17b.points|position $\mathbf r=\overrightarrow{OP}$, centre $C$, and radius $CP$}} locate $P$ on its {{phy11-06-fig-6-17b.circles|circular path}}. {{phy11-06-fig-6-17b.omega|$\boldsymbol\omega$}} points along the axis; {{phy11-06-fig-6-17b.velocity|$\mathbf v$}} is tangent and perpendicular to both $\boldsymbol\omega$ and $\mathbf r$.", c=["angular-velocity-as-a-vector-product"]),
    F("phy11-06-fig-6-17b", "axis_rotation", {"mode": "omega"},
      r"The axial part of $\mathbf r$ contributes nothing; the radius $CP$ determines the speed.", c=["angular-velocity-as-a-vector-product"]),
    FX("av-f1", "Vector relation between angular and linear velocity", r"\mathbf v=\boldsymbol\omega\times\mathbf r", r"$\mathbf v=\boldsymbol\omega\times\mathbf r$",
       where=[(r"\boldsymbol\omega", "angular-velocity vector along the fixed axis"),
              (r"\omega", "magnitude of angular velocity, in rad s$^{-1}$"),
              (r"\hat{\mathbf z}", "unit vector along the chosen positive axis"),
              (r"\mathbf r=\overrightarrow{OP}", "position vector from origin $O$ on the axis to particle $P$, in metres"),
              (r"r_\perp=CP", "perpendicular distance from the axis, in metres"),
              (r"\mathbf v", "instantaneous linear-velocity vector, in m s$^{-1}$")],
       note=r"$\omega$: rad s$^{-1}$, dimensions $[T^{-1}]$; $\mathbf r$: m, dimensions $[L]$; $\mathbf v$: m s$^{-1}$, dimensions $[LT^{-1}]$. Also $v=\omega r_\perp$.", c=["angular-velocity-as-a-vector-product"]),
    DER("av-der", r"Why $\mathbf v=\boldsymbol\omega\times\mathbf r$", r"$\mathbf r=\overrightarrow{OP}$, with $O,C$ on the axis and $\overrightarrow{CP}\perp\boldsymbol\omega$",
        [(r"\overrightarrow{OP}=\overrightarrow{OC}+\overrightarrow{CP}", "vector addition along the route $O\to C\to P$"),
         (r"\boldsymbol\omega\times\mathbf r=\boldsymbol\omega\times\overrightarrow{OC}+\boldsymbol\omega\times\overrightarrow{CP}", "distributive rule for the vector product"),
         (r"\boldsymbol\omega\times\overrightarrow{OC}=0", r"$\overrightarrow{OC}$ is parallel to the axis and to $\boldsymbol\omega$"),
         (r"|\boldsymbol\omega\times\overrightarrow{CP}|=\omega\,CP=\omega r_\perp", r"$\boldsymbol\omega$ and $\overrightarrow{CP}$ are perpendicular"),
         (r"\mathbf v=\boldsymbol\omega\times\mathbf r", "the product points along the tangent by the right-hand rule and has the velocity's magnitude")],
        r"\mathbf v=\boldsymbol\omega\times\mathbf r", r"The axial part of position contributes zero; $\boldsymbol\omega\times\mathbf r$ is the tangent velocity.",
        c=["angular-velocity-as-a-vector-product"]),
    P("av-p4", r"If $O$ is $0.3\ \mathrm m$ below C, $\mathbf r=0.4\hat{\mathbf i}+0.3\hat{\mathbf k}$ m; the axial part still gives zero, so $\mathbf v=0.8\hat{\mathbf j}\ \mathrm{m\,s^{-1}}$.", c=["angular-velocity-as-a-vector-product"]),
    SEE(EX("av-ex1", r"For dot B at $+x$, find its velocity when the table turns anticlockwise at $2\ \mathrm{rad\,s^{-1}}$.",
           [r"**Which rule?** $\mathbf v=\boldsymbol\omega\times\mathbf r$.",
            r"With $O=C$, $\boldsymbol\omega=2\hat{\mathbf k}$ and $\mathbf r=0.4\hat{\mathbf i}$, so $\mathbf v=0.8\hat{\mathbf j}\,\mathrm{m\,s^{-1}}$.",
            r"Check: this is tangent in the anticlockwise direction and its magnitude is $2(0.4)=0.8\,\mathrm{m\,s^{-1}}$."], c=["angular-velocity-as-a-vector-product"]), SPOT_ORDER),
    L("av-l1", [r"For a fixed axis, its line stays fixed. The magnitude of $\boldsymbol\omega$ may change, and reversal of the turning reverses its vector along that line.",
                 r"For rotation about one fixed point, such as a top, $\mathbf v=\boldsymbol\omega\times\mathbf r$ still holds when $\mathbf r$ is measured from that point; both magnitude and direction of $\boldsymbol\omega$ may change with time."],
      title="Fixed axis and fixed point", c=["angular-velocity-as-a-vector-product", "angular-velocity-as-a-vector-direction"]),
    CORE(TRAP("av-tr1", r"**Do not use the whole length $OP$ as the radius.** Use $CP=r_\perp$, the distance perpendicular to the axis. The part $OC$ parallel to the axis gives zero cross product.",
              r"Use distance perpendicular to the axis, not total distance from $O$.", c=["angular-velocity-as-a-vector-product"])),
    TIP("av-tip", r"Choose the origin on the axis (or at the fixed point), draw $\boldsymbol\omega$ by the screw rule, and write $\boldsymbol\omega\times\mathbf r$ in that order. Check that $\mathbf v$ is tangent and has size $\omega r_\perp$."),
    CHK("av-chk", [
        ("Viewed from above, the table rotates anticlockwise. At its $+x$ edge, the velocity points:",
         [r"$-y$", r"$+z$", r"$+y$", "towards the centre"], 2,
         r"$\hat{\mathbf k}\times\hat{\mathbf i}=\hat{\mathbf j}$, so velocity is $+y$. $-y$ reverses the cross product, $+z$ is the angular-velocity direction, and inward is radial."),
        (r"If $OP$ has $0.3\ \mathrm m$ along the axis and $0.4\ \mathrm m$ perpendicular to it, with $\omega=2\ \mathrm{rad\,s^{-1}}$, the speed is:",
         [r"$1.0\ \mathrm{m\,s^{-1}}$", r"$0.8\ \mathrm{m\,s^{-1}}$", r"$0.6\ \mathrm{m\,s^{-1}}$", r"$1.4\ \mathrm{m\,s^{-1}}$"], 1,
         r"Only the $0.4\ \mathrm m$ perpendicular part counts, giving $v=2(0.4)=0.8\ \mathrm{m\,s^{-1}}$. Using $OP=0.5\ \mathrm m$, the axial part, or adding distances gives the distractors."),
    ], explain=(r"Why does $\boldsymbol\omega\times\mathbf r$ give the velocity?",
                [r"Split $\overrightarrow{OP}$ into axial $\overrightarrow{OC}$ and radial $\overrightarrow{CP}$.", r"The axial product is zero.",
                 r"The product with $\overrightarrow{CP}$ is tangent by the right-hand rule.", r"Its magnitude is $\omega CP$."]), c=["angular-velocity-as-a-vector-product", "angular-velocity-as-a-vector-direction"]),
]

acceleration = [
    P("aa-p1", r"Our same turntable starts at $2\ \mathrm{rad\,s^{-1}}$ and speeds up steadily for $2\ \mathrm s$. **Predict first:** if it gains $1\ \mathrm{rad\,s^{-1}}$ each second, what is its final angular speed? What if it keeps turning at $2\ \mathrm{rad\,s^{-1}}$ instead? The answers are $4\ \mathrm{rad\,s^{-1}}$ and zero angular acceleration.", c=["6-6-1-angular-acceleration-definition"]),
    D("aa-d1", "Angular acceleration", r"Angular acceleration $\boldsymbol\alpha$ is the time rate of change of angular velocity.",
      latex=r"\boldsymbol\alpha=\frac{d\boldsymbol\omega}{dt}",
      quick="Angular acceleration is the time rate of change of angular velocity.", c=["6-6-1-angular-acceleration-definition"]),
    FX("aa-f1", "Angular acceleration for a fixed axis", r"\boldsymbol\alpha=\frac{d\boldsymbol\omega}{dt};\qquad \alpha=\frac{d\omega}{dt}",
       r"$\alpha=d\omega/dt$ (fixed axis)", where=[(r"\boldsymbol\alpha", "angular-acceleration vector"),
           (r"\boldsymbol\omega", "angular-velocity vector"), (r"t", "time in seconds"),
           (r"\alpha,\omega", "signed components along one chosen direction on the fixed axis")],
       note=r"SI unit rad s$^{-2}$; dimensions $[T^{-2}]$. With constant angular acceleration, $\alpha=\Delta\omega/\Delta t$.", c=["6-6-1-angular-acceleration-definition", "6-6-1-angular-acceleration-signed"]),
    P("aa-p2", r"Choose up the fixed axis as positive. Our table changes from $\omega_i=+2$ to $\omega_f=+4\ \mathrm{rad\,s^{-1}}$ in $2\ \mathrm s$, so $\alpha=(4-2)/2=+1\ \mathrm{rad\,s^{-2}}$. It gains $1\ \mathrm{rad\,s^{-1}}$ each second. If $\omega$ stays at $+2\ \mathrm{rad\,s^{-1}}$, then $\alpha=(2-2)/2=0$. If it slows from $+2$ to $0$ in $2\ \mathrm s$, then $\alpha=(0-2)/2=-1\ \mathrm{rad\,s^{-2}}$: acceleration points down although the table was turning anticlockwise.", c=["6-6-1-angular-acceleration-signed"]),
    {"id": "blk-turntable-accel-lab", "type": "figure", "level": "core", "fig_id": "turntable-accel-lab", "tool": "vt_area",
     "params": {"v0": 2, "a": 1, "t": 2, "rotation": True, "road": True, "values": True},
     "caption": r"Compare $\omega=\omega_0+\alpha t$: speeding up gives $4$, steady spin gives $2$, and slowing to rest gives $0\ \mathrm{rad\,s^{-1}}$ after $2\ \mathrm s$.",
     "presets": [{"label": "Speeding up", "values": {"v0": 2, "a": 1, "t": 2}},
                 {"label": "Steady", "values": {"v0": 2, "a": 0, "t": 2}},
                 {"label": "Slowing to rest", "values": {"v0": 2, "a": -1, "t": 2}}],
     "cards": True, "concepts": ["6-6-1-angular-acceleration-definition", "6-6-1-angular-acceleration-signed"]},
    P("aa-p3", r"Use the {{turntable-accel-lab.road|turning wheel}} and {{turntable-accel-lab.line|angular-velocity line}}. The controls labelled $v_0$ and $a$ mean $\omega_0$ in $\mathrm{rad\,s^{-1}}$ and $\alpha$ in $\mathrm{rad\,s^{-2}}$ here. Subtract the initial angular velocity from the final value and divide by $2\,\mathrm s$: the three accelerations are $+1$, $0$ and $-1\,\mathrm{rad\,s^{-2}}$.", c=["6-6-1-angular-acceleration-signed"]),
    L("aa-l1", [r"Linear displacement $s$ corresponds to angular displacement $\theta$.",
                 r"Linear velocity $\mathbf v$ corresponds to angular velocity $\boldsymbol\omega$.",
                 r"Linear acceleration $d\mathbf v/dt$ corresponds to angular acceleration $d\boldsymbol\omega/dt$.",
                 r"A changing direction of $\boldsymbol\omega$ also contributes to $\boldsymbol\alpha$ in general rotation."],
      title="Linear and angular quantities", c=["6-6-1-angular-acceleration-definition"]),
    CORE(TRAP("aa-tr1", r"**A spinning table need not have angular acceleration.** Steady $\omega=2\ \mathrm{rad\,s^{-1}}$ gives $\alpha=0$. Acceleration measures a change in angular velocity, not whether angular velocity is nonzero.",
              r"Nonzero angular velocity can have zero angular acceleration.", c=["6-6-1-angular-acceleration-definition"])),
    SEE(EX("aa-ex1", r"The turntable speeds up from $+2$ to $+4\ \mathrm{rad\,s^{-1}}$ in $2\ \mathrm s$. Find its signed angular acceleration.",
           [r"**Which rule?** For a fixed axis and steady change, use $\alpha=(\omega_f-\omega_i)/\Delta t$.",
            r"$\alpha=(4-2)/2=+1\ \mathrm{rad\,s^{-2}}$.",
            r"Check: positive acceleration agrees with increasing positive angular velocity; $(\mathrm{rad\,s^{-1}})/\mathrm s=\mathrm{rad\,s^{-2}}$."], c=["6-6-1-angular-acceleration-signed"]), FADED_SLOW),
    TIP("aa-tip", r"Choose a positive direction along the fixed axis. Subtract initial $\omega$ from final $\omega$, divide by elapsed time, and check the sign against speeding up or slowing down."),
    CHK("aa-chk", [
        (r"A turntable keeps $\omega=2\ \mathrm{rad\,s^{-1}}$ in a fixed direction. Its angular acceleration is:",
         [r"$2\ \mathrm{rad\,s^{-2}}$", r"$4\ \mathrm{rad\,s^{-2}}$", "zero", "cannot be found without radius"], 2,
         r"Angular acceleration measures change in angular velocity, so constant $\omega$ gives $\alpha=0$. The $2$ option copies angular velocity, $4$ squares it, and radius does not determine its rate of change."),
        (r"With upward positive, angular velocity changes uniformly from $+2$ to $0\ \mathrm{rad\,s^{-1}}$ in $2\ \mathrm s$. $\alpha$ is:",
         [r"$+1\ \mathrm{rad\,s^{-2}}$", r"$-1\ \mathrm{rad\,s^{-2}}$", r"$-2\ \mathrm{rad\,s^{-2}}$", r"$0\ \mathrm{rad\,s^{-2}}$"], 1,
         r"$\alpha=(0-2)/2=-1\ \mathrm{rad\,s^{-2}}$. The positive option loses the sign, $-2$ omits division by time, and zero overlooks the change.")
    ], explain=("What is angular acceleration, and why can it point opposite to angular velocity?",
                ["It is the rate of change of angular velocity.", r"The vector definition is $d\boldsymbol\omega/dt$.",
                 "For a fixed axis use the signed component.", "Slowing a positive spin gives negative angular acceleration."]),
       c=["6-6-1-angular-acceleration-definition", "6-6-1-angular-acceleration-signed"]),
]

CONCEPTS = {
    "relation-between-linear-and-angular-velo-circle": con("rv-p1", "Circular path and tangent", "Velocity at an instant points along the circle's tangent."),
    "relation-between-linear-and-angular-velo-speed": con("rv-f1", r"$v=\omega r_\perp$", "Use the point's perpendicular distance from the axis."),
    "pure-rotation-characterisation-rigid": con("pr-d1", "Common angular velocity", "Rigid parts in pure rotation share angular velocity."),
    "pure-rotation-characterisation-translation": con("pr-ct1", "Translation and rotation", "Translation shares linear velocity; rotation shares angular velocity."),
    "angular-velocity-as-a-vector-direction": con("av-d1", "Direction of angular velocity", "Use the right-handed screw rule."),
    "angular-velocity-as-a-vector-product": con("av-der", r"$\mathbf v=\boldsymbol\omega\times\mathbf r$", "Use angular velocity cross position, in that order."),
    "6-6-1-angular-acceleration-definition": con("aa-d1", "Angular acceleration", "Differentiate angular velocity with respect to time."),
    "6-6-1-angular-acceleration-signed": con("aa-f1", "Signed angular acceleration", "Subtract initial angular velocity from final, then divide by time."),
}

RECAP = [
    r"For a particle at perpendicular distance $r_\perp$ from a fixed axis, $v=\omega r_\perp$; points on the axis are stationary.",
    r"Angular velocity is $\omega=d\theta/dt$; all points of a rigid body in pure rotation share the same angular velocity.",
    r"Pure translation shares linear velocity; fixed-axis pure rotation shares angular velocity, while linear speeds may differ.",
    r"For fixed-axis rotation, $\boldsymbol\omega$ points along the axis by the right-handed screw rule and $\mathbf v=\boldsymbol\omega\times\mathbf r$.",
    r"$\boldsymbol\alpha=d\boldsymbol\omega/dt$; on a fixed axis, $\alpha=d\omega/dt$ for signed components.",
]

order = ["relation", "pure", "vector", "acceleration"]
blocks = {"relation": relation, "pure": pure, "vector": vector, "acceleration": acceleration}
NOTE = note("6.6", TOPIC["id"], TOPIC["name"],
            [sub(*SUB[k], blocks[k]) for k in order], CONCEPTS, RECAP)
NOTE["author"] = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
