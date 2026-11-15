"""6.12 Angular momentum for rotation about a fixed axis, taught from one chair story."""
from build import *


AUTHOR = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
TOPIC_ID = "8c1d5c83-b5f7-44ae-8008-9dcfb50dea8f"

EXPRESSION_KEY = "expression-for-angular-momentum-l-i-w"
TORQUE_KEY = "torque-angular-momentum-relation-for-fix"
CONSERVATION_KEY = "6-12-1-conservation-of-angular-momentum"


# Shared story: a 1.5 kg m² chair-and-rider core and two 1 kg hand-weights.
# Arms out: each weight is 0.5 m from the axis, so I = 2 kg m². The weights
# are at z = 1 m above O. Initial spin is +2 rad/s.
AXIS_FIG = {"tool": "axis_rotation", "fig_id": "axis-particle", "params": {"mode": "omega", "hints": False}}
MOI_PRESETS = [
    {"label": "Weights out", "values": {"L": 1}},
    {"label": "Closer", "values": {"L": 0.8}},
    {"label": "Closer still", "values": {"L": 0.6}},
    {"label": "Near axis", "values": {"L": 0.2}},
]

SPOT_TIME = {"type": "spot_mistake", "label": "Find the missing time", "data": {
    "title": "One line is wrong",
    "problem": r"The rider starts from rest. A steady axial torque $2\ \mathrm{N\,m}$ acts for $2\ \mathrm s$ while $I=2\ \mathrm{kg\,m^2}$. Find the change in $L_z$.",
    "lines": [r"$I=2\ \mathrm{kg\,m^2}$, $\tau_z=2\ \mathrm{N\,m}$, $t=2\ \mathrm s$",
              r"$\alpha=\tau_z/I=1\ \mathrm{rad\,s^{-2}}$",
              r"$\Delta L_z=\tau_z=2\ \mathrm{kg\,m^2\,s^{-1}}$",
              r"$\Delta L_z=2\ \mathrm{kg\,m^2\,s^{-1}}$"],
    "wrong": 2,
    "why": "Torque is the rate of change, not the change itself.",
    "fix": r"$\Delta L_z=\tau_z t=2(2)=4\ \mathrm{kg\,m^2\,s^{-1}}$."}}

FADED_ARMS = {"type": "faded", "label": "Your turn: extend the arms", "data": {
    "title": "Reverse the movement",
    "problem": r"At $I=1.5\ \mathrm{kg\,m^2}$ the rider spins at $8/3\ \mathrm{rad\,s^{-1}}$. With zero axial external torque, find $\omega$ when $I$ becomes $2\ \mathrm{kg\,m^2}$.",
    "steps": [
        {"show": r"$I_i\omega_i=I_f\omega_f$", "say": "Axial angular momentum is constant."},
        {"show": r"$L_z=1.5(8/3)=4\ \mathrm{kg\,m^2\,s^{-1}}$", "say": "Calculate the conserved quantity."},
        {"show": r"$\omega_f=4/2=2\ \mathrm{rad\,s^{-1}}$", "say": "Larger $I$ gives slower spin.",
         "ask": {"prompt": "The final angular speed?", "choices": [r"$2\ \mathrm{rad\,s^{-1}}$", r"$8/3\ \mathrm{rad\,s^{-1}}$", r"$4\ \mathrm{rad\,s^{-1}}$", r"$3\ \mathrm{rad\,s^{-1}}$"], "answer": 0,
                 "why": ["", "This assumes speed remains constant.", "This forgets to divide $L_z$ by the final $I$.", "This multiplies $1.5$ by $2$ rather than conserving $I\omega$. "]}}
    ],
    "result": r"$2\ \mathrm{rad\,s^{-1}}$"}}


# ---------------------------------------------------------------------------
# 1. Expression for angular momentum of a body rotating about a fixed axis
expression = [
    P("ex-p1", r"A rider on a swivel chair holds a $1\ \mathrm{kg}$ weight in each hand. The two 1 kg weights are opposite each other, each 0.5 m from the axis and 1 m above O. The rest of the rider and chair forms a symmetric core with moment of inertia $1.5\ \mathrm{kg\,m^2}$, unchanged as the hands move. Treat each weight as a point mass, and include the arms in the core. With the weights out, $I=1.5+2(1)(0.5)^2=2\ \mathrm{kg\,m^2}$. **Predict first:** must one weight's angular momentum about O point straight up the axis?",
      c=["e44-particle", "e44-components"]),
    CONTRAST("ex-ct1", "One weight, two origins", AXIS_FIG,
        [{"title": "Origin O below C", "tone": "blue", "facts": [["height", r"$OC=1\ \mathrm m$"], ["radius", r"$CP=0.5\ \mathrm m$"], ["full angular momentum", r"$\mathbf l=(-\hat{\mathbf i}+0.5\hat{\mathbf k})\ \mathrm{kg\,m^2\,s^{-1}}$"]]},
         {"title": "Origin C", "tone": "green", "facts": [["radius", r"$CP=0.5\ \mathrm m$"], ["full angular momentum", r"$\mathbf l=0.5\hat{\mathbf k}\ \mathrm{kg\,m^2\,s^{-1}}$"]]}],
        r"The same $1\ \mathrm{kg}$ weight spins at $2\ \mathrm{rad\,s^{-1}}$ in both cases. Angular momentum is about a chosen point; its perpendicular component can depend on that choice.",
        c=["e44-particle", "e44-components"], caption="P circles C; CP is perpendicular to the axis and OP runs from O to P."),
    P("ex-p2", r"The scene is qualitative. In our story, the fixed $z$-axis passes through O and C. {{axis-particle.axes|The fixed $z$-axis through O}} sets the direction of $\hat{\mathbf k}$. {{axis-particle.points|The particle P and its circle centre C}} show the path; {{axis-particle.points|the position and perpendicular radius}} are $\mathbf{OP}$ and $\mathbf{CP}$. At P, {{axis-particle.velocity|the tangential velocity}} points along the motion, while {{axis-particle.omega|angular velocity along the axis}} points along $+z$. Tangential means along the direction of motion, at right angles to the circle's radius.", c=["e44-particle"]),
    D("ex-d1", "Angular momentum of a particle and a system",
      r"For a typical particle $\mathbf l=\mathbf r\times\mathbf p$. For a system of $N$ particles, $\mathbf L=\sum_{i=1}^{N}\mathbf r_i\times\mathbf p_i$. Here $N$ is the number of particles in the system, $\mathbf r_i=\mathbf{OP}_i$ is the position vector from O, $\mathbf p_i=m_i\mathbf v_i$ is linear momentum, and $\mathbf L$ is the vector sum of the particles' angular momenta.",
      latex=r"\mathbf l=\mathbf r\times\mathbf p,\qquad \mathbf L=\sum_{i=1}^{N}\mathbf r_i\times\mathbf p_i",
      quick=r"$\mathbf l=\mathbf r\times\mathbf p$; add each particle's vector to get $\mathbf L$.", c=["e44-particle"]),
    FX("ex-f1", "Angular momentum and its axial component", r"\mathbf l=\mathbf r\times\mathbf p;\quad \mathbf l_z=mr_\perp^2\omega\hat{\mathbf k}",
       r"$\mathbf l=\mathbf r\times\mathbf p$ and $\mathbf l_z=mr_\perp^2\omega\hat{\mathbf k}$",
       where=[(r"\mathbf r=\mathbf{OP}", "position vector from O to the particle P"), (r"\mathbf p=m\mathbf v", "linear momentum; $m$ is mass and $\mathbf v$ is velocity"),
              (r"r_\perp=CP", "perpendicular distance of P from the axis"), (r"\omega", "signed angular velocity component along the axis"), (r"\hat{\mathbf k}", "unit vector along the positive $z$-axis")],
       note=r"$\mathbf l$ and $\mathbf l_z$ have unit $\mathrm{kg\,m^2\,s^{-1}}$ and dimensions $[\mathrm{ML^2T^{-1}}]$. The full vector need not point along $z$.", c=["e44-particle", "e44-components"]),
    DER("ex-der1", "Split one particle's angular momentum", r"$\mathbf r=\mathbf{OP}=\mathbf{OC}+\mathbf{CP}$; $\mathbf p=m\mathbf v$; in general $v=|\omega|r_\perp$; for this derivation $\omega$ is positive along $+z$.",
        [(r"\mathbf r=\mathbf{OC}+\mathbf{CP}", "Walk from O to C, then from C to P."),
         (r"\mathbf l=(\mathbf{OC}+\mathbf{CP})\times m\mathbf v=\mathbf{OC}\times m\mathbf v+\mathbf{CP}\times m\mathbf v", "Distribute the vector product and use $\mathbf p=m\mathbf v$."),
         (r"v=|\omega|r_\perp", "P's speed is nonnegative; here $\omega>0$, so $v=\omega r_\perp$."),
         (r"\mathbf{CP}\times m\mathbf v=r_\perp mv\hat{\mathbf k}=mr_\perp^2\omega\hat{\mathbf k}=\mathbf l_z", "CP and the tangent are perpendicular; the right-hand rule gives $+z$."),
         (r"\mathbf l=\mathbf l_z+\mathbf{OC}\times m\mathbf v", "OC lies on the axis, so its cross product with the tangent is perpendicular to $z$.")],
        r"\mathbf l_z=mr_\perp^2\omega\hat{\mathbf k},\qquad \mathbf l_\perp=\mathbf{OC}\times m\mathbf v,\qquad \mathbf l=\mathbf l_z+\mathbf l_\perp",
        r"A particle's axial angular momentum is $mr_\perp^2\omega$; its full angular momentum can tilt.", c=["e44-particle", "e44-components"]),
    P("ex-p3", r"At this instant, $\mathbf{CP}=0.5\hat{\mathbf i}\ \mathrm m$, $\mathbf{OC}=1\hat{\mathbf k}\ \mathrm m$, and $\boldsymbol\omega=2\hat{\mathbf k}\ \mathrm{rad\,s^{-1}}$. Thus $\mathbf v=1\hat{\mathbf j}\ \mathrm{m\,s^{-1}}$ and $\mathbf p=1\hat{\mathbf j}\ \mathrm{kg\,m\,s^{-1}}$. The axial part is $\mathbf l_z=0.5\hat{\mathbf k}$; the other part is $\mathbf{OC}\times\mathbf p=-1\hat{\mathbf i}$. So $\mathbf l=(-\hat{\mathbf i}+0.5\hat{\mathbf k})\ \mathrm{kg\,m^2\,s^{-1}}$. Its full vector tilts although its $z$-part points up.", c=["e44-components"]),
    DER("ex-der2", "Add the particles of a rigid body", r"Each particle has perpendicular radius $r_i$, mass $m_i$, circle centre $C_i$ and velocity $\mathbf v_i$. All particles share $\omega$.",
        [(r"\mathbf L=\sum_i\mathbf l_i=\sum_i\mathbf l_{iz}+\sum_i\mathbf{OC}_i\times m_i\mathbf v_i", "Add the particle angular-momentum vectors."),
         (r"\mathbf L_\perp=\sum_i\mathbf{OC}_i\times m_i\mathbf v_i", "These terms are perpendicular to the axis."),
         (r"\mathbf L_z=(\sum_i m_i r_i^2)\omega\hat{\mathbf k}=I\omega\hat{\mathbf k}", "Every particle has the body's same $\omega$; by definition $I=\sum_i m_i r_i^2$."),
         (r"\mathbf L=\mathbf L_z+\mathbf L_\perp", "The axial and perpendicular components make the full vector.")],
        r"\mathbf L_z=I\omega\hat{\mathbf k},\qquad \mathbf L_\perp=\sum_i\mathbf{OC}_i\times m_i\mathbf v_i,\qquad \mathbf L=\mathbf L_z+\mathbf L_\perp",
        r"For a symmetric body, opposite particles cancel $\mathbf L_\perp$; then $\mathbf L=I\omega\hat{\mathbf k}$.", c=["e44-body", "e44-components"]),
    FX("ex-f2", "Moment of inertia and total angular momentum", r"I=\sum_i m_i r_i^2;\quad \mathbf L_z=I\omega\hat{\mathbf k};\quad \mathbf L=\mathbf L_z+\mathbf L_\perp",
       r"$I=\sum_i m_i r_i^2$ and $\mathbf L_z=I\omega\hat{\mathbf k}$",
       where=[(r"I", "moment of inertia about the fixed axis"), (r"m_i", "mass of particle $i$"), (r"r_i", "perpendicular distance of particle $i$ from the axis"),
              (r"\omega", "common signed angular velocity component along the axis"), (r"\mathbf L_\perp", "total angular momentum perpendicular to the axis")],
       note=r"$I$: $\mathrm{kg\,m^2}$, dimensions $[\mathrm{ML^2}]$. $\omega$: $\mathrm{rad\,s^{-1}}$, dimensions $[\mathrm{T^{-1}}]$.", c=["e44-body"]),
    P("ex-p4", r"Symmetry here means the mass distribution matches after a half-turn around the axis. Each particle then has an equal-mass partner on opposite sides of the same circle, across its centre, with the same $\mathbf{OC}_i$ and the opposite velocity. Their perpendicular contributions cancel, while their axial contributions add. Thus for these symmetric bodies, $\mathbf L_\perp=0$ and $\mathbf L=\mathbf L_z=I\omega\hat{\mathbf k}$. Without that symmetry, the full $\mathbf L$ need not lie along the axis. In translation, $\mathbf p=m\mathbf v$ is always parallel to $\mathbf v$; rotation does not guarantee that $\mathbf l$ is parallel to $\boldsymbol\omega$.", c=["e44-body", "e44-components"]),
    CARDS("ex-cards", "One weight and its opposite", [
        {"title": "Weight A", "tone": "red", "latex": [r"\mathbf l_A=-1\hat{\mathbf i}+0.5\hat{\mathbf k}"], "result": r"$\mathrm{kg\,m^2\,s^{-1}}$"},
        {"title": "Weight B", "tone": "blue", "latex": [r"\mathbf{CP}_B=-0.5\hat{\mathbf i}", r"\mathbf v_B=-1\hat{\mathbf j}", r"\mathbf l_B=+1\hat{\mathbf i}+0.5\hat{\mathbf k}"], "result": r"$\mathrm{kg\,m^2\,s^{-1}}$"}],
        caption=r"Across-axis parts cancel; the axial parts give $1\hat{\mathbf k}$. The symmetric core contributes $1.5(2)\hat{\mathbf k}=3\hat{\mathbf k}$, making $\mathbf L=4\hat{\mathbf k}\ \mathrm{kg\,m^2\,s^{-1}}$.", c=["e44-body"]),
    L("ex-l1", [r"$\mathbf L_z=I\omega\hat{\mathbf k}$ for fixed-axis rotation.", r"The full vector equals $\mathbf L_z$ when the perpendicular contributions cancel.", r"In general, $\mathbf L$ can have a perpendicular part.",
                 r"For a thin rod of mass $M$ and length $a$ rotating about an axis through one end perpendicular to the rod, $I=Ma^2/3$. Choose O on the axis away from the rod's plane: the rod has no equal-mass partners on opposite sides of the axis to cancel the perpendicular contributions, so the full $\mathbf L$ need not equal $\mathbf L_z$."],
      title="Read the result correctly", c=["e44-body", "e44-components"]),
    CORE(TRAP("ex-tr1", r"Do not use $\mathbf L=I\boldsymbol\omega$ for every rigid body. Only the axial component is always $I\omega\hat{\mathbf k}$. Check that perpendicular contributions cancel before claiming equality for the full vector.",
              r"$I\omega$ is axial angular momentum; the full vector can tilt.", c=["e44-components"])),
    CORE(TIP("ex-tip1", r"Fix O and the axis. Resolve each $\mathbf r$ into $\mathbf{OC}+\mathbf{CP}$. Sum axial parts using $I\omega$; test whether perpendicular parts cancel.")),
    CHK("ex-chk", [
        (r"At the stated instant, what is the first weight's angular momentum about O?", [r"$0.5\hat{\mathbf k}\ \mathrm{kg\,m^2\,s^{-1}}$", r"$(-\hat{\mathbf i}+0.5\hat{\mathbf k})\ \mathrm{kg\,m^2\,s^{-1}}$", r"$(\hat{\mathbf i}+0.5\hat{\mathbf k})\ \mathrm{kg\,m^2\,s^{-1}}$", r"$1\hat{\mathbf j}\ \mathrm{kg\,m^2\,s^{-1}}$"], 1,
         r"A drops $\mathbf{OC}\times\mathbf p$; C reverses $\hat{\mathbf k}\times\hat{\mathbf j}=-\hat{\mathbf i}$; D confuses angular momentum with momentum and has the wrong direction."),
        ("For the two opposite weights, which contributions cancel?", ["axial parts", "both axial and perpendicular parts", "perpendicular parts", "velocities are equal, so neither cancels"], 2,
         "A is wrong because axial parts both point along +z; B is wrong because the axial parts add; D is wrong because the velocities are opposite, not equal."),
    ], explain=("Why can one weight's full angular momentum tilt while the whole symmetric chair's angular momentum points along the axis?",
                [r"Split $\mathbf r$ into axial and radial parts; their products give perpendicular and axial terms.", "Opposite equal weights have opposite perpendicular terms.", "Their axial parts add, as do those of the symmetric core."]), c=["e44-body", "e44-components"]),
]


# ---------------------------------------------------------------------------
# 2. Torque and the axial angular-momentum component
torque_relation = [
    P("tr-p1", r"Keep the same rider's arms out, so $I=2\ \mathrm{kg\,m^2}$. A friend applies a steady $2\ \mathrm{N\,m}$ external torque about the chair's vertical axis, starting from rest. **Predict first:** if the push lasts twice as long, what happens to the change in $L_z$? In $2\ \mathrm s$ the change is $4\ \mathrm{kg\,m^2\,s^{-1}}$; in $1\ \mathrm s$ it is $2\ \mathrm{kg\,m^2\,s^{-1}}$. The torque is external because it comes from outside the rider–chair system.", c=["ac212-law", "ac212-fixed"]),
    D("tr-d1", "Torque-angular momentum relation", r"The time rate of total angular momentum of a system of particles about a point is equal to the total external torque on the system taken about the same point. A rate is a change per unit time.",
      latex=r"\frac{d\mathbf L}{dt}=\boldsymbol\tau_{\mathrm{ext}}", quick=r"$d\mathbf L/dt=\boldsymbol\tau_{\mathrm{ext}}$, about the same point.", c=["ac212-law"]),
    FX("tr-f1", "Axial torque for fixed-axis rotation", r"\tau_z=\frac{d}{dt}(I\omega);\quad I\text{ constant}:\ \tau_z=I\alpha",
       r"$\tau_z=d(I\omega)/dt$; when $I$ is constant, $\tau_z=I\alpha$",
       where=[(r"\tau_z", "signed external torque component along the fixed $z$-axis"), (r"I", "moment of inertia about that axis"),
              (r"\omega", "signed angular velocity component along the axis"), (r"\alpha=d\omega/dt", "signed angular acceleration")],
       note=r"$\tau_z$: $\mathrm{N\,m}$, dimensions $[\mathrm{ML^2T^{-2}}]$. $\alpha$: $\mathrm{rad\,s^{-2}}$, dimensions $[\mathrm{T^{-2}}]$.", c=["ac212-law", "ac212-fixed"]),
    DER("tr-der1", "Derive the fixed-axis torque equation", r"The system law is $d\mathbf L/dt=\boldsymbol\tau_{\mathrm{ext}}$; $\hat{\mathbf k}$ is fixed.",
        [(r"\mathbf L_z=I\omega\hat{\mathbf k}", "Sum the axial particle contributions found above."),
         (r"\frac{d\mathbf L_z}{dt}=\left[\frac{d(I\omega)}{dt}\right]\hat{\mathbf k}", "The axis is fixed, so $\hat{\mathbf k}$ does not change."),
         (r"\tau_z=\frac{d(I\omega)}{dt}", r"Take the $z$ component of the system law; $\tau_z$ is signed."),
         (r"I\text{ constant}:\quad \tau_z=I\frac{d\omega}{dt}=I\alpha", r"Take constant $I$ outside the derivative and use $\alpha=d\omega/dt$.")],
        r"\tau_z=\frac{d(I\omega)}{dt};\qquad I\text{ constant}:\ \tau_z=I\alpha",
        r"$\tau_z=d(I\omega)/dt$; for constant $I$, $\tau_z=I\alpha$.", c=["ac212-law", "ac212-fixed"]),
    P("tr-p2", r"Only the external torque component along the axis controls $L_z$. If the **total** external torque is purely axial, $\boldsymbol\tau_{\mathrm{ext}}=\tau_z\hat{\mathbf k}$, then $d\mathbf L_z/dt=\tau_z\hat{\mathbf k}$ and $d\mathbf L_\perp/dt=0$: the perpendicular component stays constant. A fixed axis alone does not promise zero perpendicular torque; supports can exert one. The relation $\tau_z=I\alpha$ also needs fixed $I$.", c=["ac212-law", "ac212-fixed"]),
    L("tr-l1", ["Use the same origin for torque and angular momentum.", "Project the vector equation onto the fixed axis.", r"Use $\tau_z=I\alpha$ only when $I$ is constant.", r"If $I$ changes, use $\tau_z=d(I\omega)/dt$.", r"The earlier work–kinetic-energy route also gives $\tau=I\alpha$ for constant $I$."], title="Choose the right fixed-axis rule", c=["ac212-law", "ac212-fixed"]),
    SEE(EX("tr-ex1", r"The rider and chair start from rest with arms out. A constant $2\ \mathrm{N\,m}$ external axial torque acts for $2\ \mathrm s$. Find $\alpha$, final $\omega$, and $L_z$.",
        [r"**Which rule?** $\tau_z=I\alpha$ because the arms stay out and $I=2\ \mathrm{kg\,m^2}$ is fixed.",
         r"$\alpha=\tau_z/I=2/2=1\ \mathrm{rad\,s^{-2}}$.",
         r"Starting from rest, $\omega=0+\alpha t=1(2)=2\ \mathrm{rad\,s^{-1}}$.",
         r"$L_z=I\omega=2(2)=4\ \mathrm{kg\,m^2\,s^{-1}}$.",
         r"Check independently: $\Delta L_z=\tau_z\Delta t=2(2)=4\ \mathrm{kg\,m^2\,s^{-1}}$, matching the final value from rest."], c=["ac212-law", "ac212-fixed"]), SPOT_TIME),
    CORE(TRAP("tr-tr1", r"Do not conclude $\alpha=0$ from $\tau_z=0$ while the rider moves her arms. When $I$ changes, use $d(I\omega)/dt=0$: $\omega$ can change.", r"$\tau_z=I\alpha$ requires constant $I$.", c=["ac212-fixed"])),
    CORE(TIP("tr-tip1", r"Write the axis equation first. Test whether $I$ is fixed. Then check units and the sign of the result.")),
    CHK("tr-chk", [
        (r"The arms-out chair has $I=2\ \mathrm{kg\,m^2}$ and $\alpha=1\ \mathrm{rad\,s^{-2}}$. Its external axial torque is:", [r"$1\ \mathrm{N\,m}$", r"$4\ \mathrm{N\,m}$", r"$0.5\ \mathrm{N\,m}$", r"$2\ \mathrm{N\,m}$"], 3,
         r"$I\alpha=2(1)=2\ \mathrm{N\,m}$. $4$ squares $I$; $0.5$ divides $\alpha$ by $I$; $1$ ignores $I$."),
        ("Which conclusion follows if the total external torque has only a z component?", [r"$\mathbf L_\perp=0$", r"$\mathbf L_\perp$ is constant", r"$L_z$ must be constant", "$I$ must be constant"], 1,
         "A constant need not be zero; nonzero axial torque changes $L_z$; and torque direction does not fix the mass distribution."),
    ], explain=(r"Derive the fixed-axis torque law and say when it reduces to $I\alpha$.",
                [r"$\mathbf L_z=I\omega\hat{\mathbf k}$.", r"$\hat{\mathbf k}$ is fixed.", r"Project $d\mathbf L/dt=\boldsymbol\tau_{\mathrm{ext}}$ onto $z$.", r"Constant $I$ gives $I\,d\omega/dt=I\alpha$. "]), c=["ac212-law", "ac212-fixed"]),
]


# ---------------------------------------------------------------------------
# 3. Conservation of angular momentum
conservation = [
    P("co-p1", r"Sit on a {{phy11-06-fig-6-32-a.chair|swivel chair, whose seat turns about a pivot}}, feet off the ground. A friend spins the {{phy11-06-fig-6-32-a.person|rider}} with arms close, then releases the chair. **Predict first:** when she stretches her arms horizontally, does she spin faster, slower, or at the same speed? The {{phy11-06-fig-6-32-a.axis|fixed vertical axis}} is the axis to track. A {{phy11-06-fig-6-32-b.person|diver}} leaves the {{phy11-06-fig-6-32-b.board|diving board}} and can tuck to turn faster; the board is the platform from which the diver jumps.", c=["908-law", "908-app"]),
    F("phy11-06-fig-6-32", "panels", {"columns": 1, "panels": [{"tool": "spin_change", "params": {"kind": "chair"}}, {"tool": "spin_change", "params": {"kind": "diver"}}]}, "Press Play: compare extended and tucked positions.", c=["908-app"]),
    D("co-d1", "Conservation of angular momentum", r"When the total external torque is zero, the total angular momentum of the system is conserved: it stays unchanged in time. For rotation about a fixed axis, if the external axial torque $\tau_z=0$, then $L_z=I\omega$ is constant.",
      latex=r"\tau_z=0\ \Rightarrow\ L_z=I\omega=\text{constant}", quick=r"Zero axial torque conserves $L_z=I\omega$.", c=["908-law"]),
    FX("co-f1", "Conserved angular momentum for the story", r"L_z=I\omega=\text{constant}", r"$L_z=I\omega$ stays constant when $\tau_z=0$",
       where=[(r"L_z", "signed angular-momentum component along the chair's fixed axis"), (r"I", "moment of inertia about that axis"), (r"\omega", "signed angular velocity component along the axis"), (r"\tau_z", "external torque component along the axis")],
       note=r"For the symmetric chair spinning in the positive direction, $L=L_z$.", c=["908-law"]),
    P("co-p2", r"Keep the feet clear of the ground and neglect friction in the chair mechanism. After the friend releases the chair, external axial torque is negligible. Extending the arms moves mass farther from the axis, raising $I$ and lowering $\omega$; pulling them in reverses the change. The lab shows only the two weights. Add the chair-and-rider core's $1.5\ \mathrm{kg\,m^2}$ to their moment of inertia to get the whole-system value. As the distances of the {{weights-lab.masses|weights}} from the {{weights-lab.axis|axis}} change, what happens to their moment of inertia? Each {{weights-lab.dims|distance shown}} is half the separation slider $L$.", c=["908-law", "908-app"]),
    {"id": "weights-lab", "type": "figure", "level": "core", "fig_id": "weights-lab", "tool": "moment_of_inertia",
     "params": {"body": "dumbbell", "M": 2, "L": 1, "omega": 2, "values": True, "scale": False},
     "caption": r"Tap each case and compare the labelled distances and the weights' moments of inertia: $0.50$, $0.32$, $0.18$ and $0.02\ \mathrm{kg\,m^2}$. Add $1.5\ \mathrm{kg\,m^2}$ for the chair and rider. If total $I\omega$ stays fixed, what happens to the spin speed? The displayed speed is fixed at $2\ \mathrm{rad\,s^{-1}}$.",
     "presets": MOI_PRESETS, "cards": True, "concepts": ["908-law", "908-app"]},
    CARDS("co-cards", "Same conserved angular momentum, both directions", [
        {"title": "Arms out → in", "tone": "blue", "latex": [r"I_{\mathrm{out}}\omega_{\mathrm{out}}=I_{\mathrm{in}}\omega_{\mathrm{in}}", r"2(2)=1.5\omega_{\mathrm{in}}", r"\omega_{\mathrm{in}}=4/1.5"], "result": r"$8/3\ \mathrm{rad\,s^{-1}}$"},
        {"title": "Arms in → out", "tone": "green", "latex": [r"1.5(8/3)=2\omega_{\mathrm{out}}", r"\omega_{\mathrm{out}}=4/2"], "result": r"$2\ \mathrm{rad\,s^{-1}}$"}],
        caption="Angular momentum is unchanged, not angular speed.", c=["908-law", "908-app"]),
    L("co-l1", ["A circus acrobat changes body shape to control turning.", "A diver tucks to turn faster.", "Skaters and classical Indian or western dancers move their arms during a pirouette, a spin on the toes of one foot.", "For each spin, use the zero-axial-torque approximation during the motion."], title="Where the principle is used", c=["908-app"]),
    SEE(EX("co-ex1", r"The chair spins at $2\ \mathrm{rad\,s^{-1}}$ with $I=2\ \mathrm{kg\,m^2}$. With zero external axial torque the rider brings the weights to the axis, leaving $I=1.5\ \mathrm{kg\,m^2}$. Find the final speed.",
        [r"**Which rule?** $I_i\omega_i=I_f\omega_f$ because axial angular momentum is conserved.",
         r"Initially $L_z=2(2)=4\ \mathrm{kg\,m^2\,s^{-1}}$.",
         r"$\omega_f=L_z/I_f=4/1.5=8/3\approx2.67\ \mathrm{rad\,s^{-1}}$.",
         r"Check: $1.5(8/3)=4\ \mathrm{kg\,m^2\,s^{-1}}$, and the smaller $I$ gives a higher speed."], c=["908-law", "908-app"]), FADED_ARMS),
    CORE(TRAP("co-tr1", r"Zero axial torque does not keep $\omega$ fixed. It keeps $I\omega$ fixed, so $I$ and $\omega$ can change in opposite directions.", r"Zero axial torque conserves $I\omega$, not necessarily $\omega$.", c=["908-law"])),
    CORE(TRAP("co-tr2", r"Zero axial torque does not guarantee that the full vector $\mathbf L$ is constant. A perpendicular external torque can change $\mathbf L_\perp$. Zero total external torque conserves the full $\mathbf L$.", r"Zero axial torque conserves $L_z$; zero total torque conserves $\mathbf L$.", c=["908-law"])),
    CORE(TIP("co-tip1", r"Choose the system and axis. Decide whether external axial torque is negligible. Calculate initial $I\omega$, equate it to final $I\omega$, and check the direction of the speed change.")),
    CHK("co-chk", [
        ("The story rider pulls in her arms. Which pair is correct after the change?", [r"$I=1.5\ \mathrm{kg\,m^2},\ \omega=8/3\ \mathrm{rad\,s^{-1}}$", r"$I=1.5\ \mathrm{kg\,m^2},\ \omega=2\ \mathrm{rad\,s^{-1}}$", r"$I=2\ \mathrm{kg\,m^2},\ \omega=8/3\ \mathrm{rad\,s^{-1}}$", r"$I=1.5\ \mathrm{kg\,m^2},\ \omega=3/2\ \mathrm{rad\,s^{-1}}$"], 0,
         r"$I\omega=4$; with $I=1.5$, $\omega=8/3$. The first option keeps the original inertia; the second keeps the original speed; the fourth inverts the result."),
        ("An external torque has no component along the chair axis, but may have components across it. What must stay constant?", ["full $\\mathbf L$", "$\\omega$", "$L_z$", "$I$"], 2,
         "A perpendicular torque can change full $\\mathbf L$; changing $I$ can change $\\omega$; moving the arms can change $I$."),
    ], explain=("Explain the chair experiment from the initial spin through extending and retracting the arms.",
                ["Feet are off the ground and chair friction is neglected after release.", r"Zero axial torque keeps $I\omega$ constant.", "Extending the arms raises $I$ and slows the spin.", "Retracting the arms lowers $I$ and speeds the spin."]), c=["908-law", "908-app"]),
]


CONCEPTS = {
    "e44-particle": con("ex-f1", "Angular momentum of one particle", r"Use $\mathbf l=\mathbf r\times\mathbf p$ about the chosen point."),
    "e44-components": con("ex-der1", "Axial part versus full vector", "Separate the axial and perpendicular contributions before using $I\\omega$."),
    "e44-body": con("ex-der2", "Angular momentum of a rotating body", r"Sum the axial terms as $I\omega\hat{\mathbf k}$ and check whether the other terms cancel."),
    "ac212-law": con("tr-der1", "Torque changes axial angular momentum", r"Project $d\mathbf L/dt=\boldsymbol\tau_{ext}$ onto the fixed axis."),
    "ac212-fixed": con("tr-f1", r"When $\tau_z=I\alpha$ applies", r"Use $\tau_z=I\alpha$ only for constant $I$; otherwise use $d(I\omega)/dt."),
    "908-law": con("co-d1", "Conservation about a fixed axis", r"Zero external axial torque keeps $L_z=I\omega$ constant."),
    "908-app": con("co-p2", "Changing spin by moving mass", "Pulling mass inward lowers I and raises angular speed when axial angular momentum is conserved."),
}

RECAP = [
    r"For one particle, $\mathbf l=\mathbf r\times\mathbf p$; for a system, $\mathbf L=\sum_i\mathbf r_i\times\mathbf p_i$.",
    r"A rotating particle has $\mathbf l_z=mr_\perp^2\omega\hat{\mathbf k}$; its full $\mathbf l$ can have a perpendicular part.",
    r"For a body, $I=\sum_i m_i r_i^2$, $\mathbf L_z=I\omega\hat{\mathbf k}$, and $\mathbf L=\mathbf L_z+\mathbf L_\perp$.",
    r"Symmetry can cancel $\mathbf L_\perp$, giving $\mathbf L=I\omega\hat{\mathbf k}$; this is not true for every body.",
    r"$\tau_z=d(I\omega)/dt$; only when $I$ is constant does this become $\tau_z=I\alpha$.",
    r"Zero external axial torque conserves $L_z=I\omega$; zero total torque conserves the full $\mathbf L$.",
]

NOTE = note("6.12", TOPIC_ID, "Angular momentum in case of rotation about a fixed axis", [
    sub(EXPRESSION_KEY, "e44a8515-b0b7-41fe-a304-b32aa6a58c5a", "Expression for Angular Momentum (L = I w)", expression),
    sub(TORQUE_KEY, "ac21221e-662c-45fd-90a3-078784af7d5f", "Torque-angular momentum relation for fixed-axis rotation", torque_relation),
    sub(CONSERVATION_KEY, "908bdbaf-70dc-4f0a-b655-796c26a60ab7", "6.12.1 Conservation of angular momentum", conservation),
], CONCEPTS, RECAP)
NOTE["author"] = AUTHOR
