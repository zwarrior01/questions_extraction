"""6.11 Dynamics of rotational motion about a fixed axis, written to the teacher's plan."""
from build import *


TOPIC_ID = "6b3ccdce-8408-4fe1-b1f8-15a5ec225543"
SUBTOPICS = {
    "components-effective-for-fixed-axis-rota": (
        "86db552d-512a-42dd-ac50-843a67bcf7c4",
        "Components Effective for Fixed-Axis Rotation",
    ),
    "work-power-and-energy-in-rotational-moti": (
        "3626b8c3-cf0f-4f69-99fc-5e4d0f4c1c06",
        "Work, Power, and Energy in Rotational Motion",
    ),
    "torque-and-angular-acceleration-tau-i-al": (
        "080dc45d-0f08-4090-8ef7-7fa7d1347fa9",
        "Torque and Angular Acceleration (Tau = I alpha)",
    ),
}

# Source figure parameters are copied verbatim from 6.11.json.
TABLE_62 = {
    "columns": ["", "Linear Motion", "Rotational Motion about a Fixed Axis"],
    "rows": [
        ["1", "Displacement x", "Angular displacement θ"],
        ["2", "Velocity v = dx/dt", "Angular velocity ω = dθ/dt"],
        ["3", "Acceleration a = dv/dt", "Angular acceleration α = dω/dt"],
        ["4", "Mass M", "Moment of inertia I"],
        ["5", "Force F = Ma", "Torque τ = I α"],
        ["6", "Work dW = F ds", "Work W = τ dθ"],
        ["7", "Kinetic energy K = Mv²/2", "Kinetic energy K = Iω²/2"],
        ["8", "Power P = F v", "Power P = τω"],
        ["9", "Linear momentum p = Mv", "Angular momentum L = Iω"],
    ],
}

FIG_630 = {
    "axes": {"at": [0, 0], "x": 4.2, "y": 3.3, "xl": "x′", "yl": "y′", "origin": "C"},
    "points": [
        {"id": "P1", "at": [2.8191, 1.0261], "label": "P_1", "pos": "se", "dot": True},
        {"id": "P1b", "at": [2.4871, 1.6776], "label": "P_1′", "pos": "nw", "dot": True},
    ],
    "curves": [{
        "points": [[3, 0], [2.9886, 0.2615], [2.9544, 0.5209], [2.8978, 0.7765], [2.8191, 1.0261],
                   [2.7189, 1.2679], [2.5981, 1.5], [2.4575, 1.7207], [2.2981, 1.9284], [2.1213, 2.1213],
                   [1.9284, 2.2981], [1.7207, 2.4575], [1.5, 2.5981], [1.2679, 2.7189], [1.0261, 2.8191],
                   [0.7765, 2.8978]],
        "color": "ink", "arrows": [1],
    }],
    "lines": [
        {"from": [0, 0], "to": "P1b", "dashed": False},
        {"from": "P1", "to": [3.8527, 1.4023]},
        {"from": "P1", "to": [2.4771, 1.9658]},
    ],
    "vectors": [
        {"label": "r_1", "from": [0, 0], "to": "P1", "side": "r", "at": 0.6},
        {"label": "F_1", "mag": 1.5, "angle": 55, "from": "P1", "color": "v"},
    ],
    "arcs": [
        {"at": [0, 0], "from": 0, "to": 20, "label": "θ", "r": 44},
        {"at": [0, 0], "from": 20, "to": 34, "label": "dθ", "r": 92},
        {"at": "P1", "from": 20, "to": 55, "label": "α_1", "r": 26},
        {"at": "P1", "from": 55, "to": 110, "label": "φ_1", "r": 40},
    ],
    "texts": [{"at": [2.55, 1.45], "text": "ds_1", "anchor": "end"}],
}

FLYWHEEL = {"M": 20, "R": 0.2, "F": 25, "s": 2}


components = [
    P("fx-predict", r"A flywheel turns about a fixed line called its axle. Pull the cord around the rim, then push along the axle. **Predict first:** which force changes the wheel’s rotation about its axle? The cord pulls steadily with $25\ \mathrm N$ on a rim of radius $0.20\ \mathrm m$.", c=["components-effective-for-fixed-axis-rota-axis"]),
    CONTRAST(
        "fx-contrast", "Two directions of push at the rim",
        {"tool": "vector_diagram", "fig_id": "wheel-force-contrast", "params": {
            "circles": [{"at": [0, 0], "r": 2}],
            "points": [{"id": "P", "at": [2, 0], "label": "P", "dot": True}],
            "vectors": [
                {"label": "F_t", "from": "P", "mag": 1.5, "angle": 270, "color": "v"},
                {"label": "F_r", "from": "P", "mag": 1.5, "angle": 0, "color": "green"},
            ],
            "axes": {"at": [0, 0], "x": 2.8, "y": 2.5, "origin": "C"},
        }},
        [
            {"title": "Tangential pull", "tone": "blue", "facts": [["force", r"$F=25\ \mathrm N$"], ["rim radius", r"$R=0.20\ \mathrm m$"], ["axial torque", r"$\tau_z=5.0\ \mathrm{N\,m}$"]]},
            {"title": "Radial pull", "tone": "green", "facts": [["force", r"$F=25\ \mathrm N$"], ["rim radius", r"$R=0.20\ \mathrm m$"], ["axial torque", r"$\tau_z=0$ "]]},
        ],
        r"The component across the radius turns the wheel. The radial component has no torque along the axle. These are alternative pushes, not two forces applied together.",
        c=["components-effective-for-fixed-axis-rota-axis", "components-effective-for-fixed-axis-rota-force"],
    ),
    D("fx-definition", "Effective torque about a fixed axis", r"Since the axis is fixed, only those components of torques, which are along the direction of the fixed axis need to be considered in our discussion. Only these components can cause the body to rotate about the axis.",
      latex=r"\tau_z=(\mathbf r\times\mathbf F)\cdot\hat{\mathbf z}",
      quick=r"Only the component of torque along the fixed axis changes rotation about that axis.", c=["components-effective-for-fixed-axis-rota-axis"]),
    FX("fx-formula", "Effective torque about the fixed axis", r"\tau_z=(\mathbf r\times\mathbf F)\cdot\hat{\mathbf z}=(\mathbf r_\perp\times\mathbf F_\perp)\cdot\hat{\mathbf z}=r_\perp F_\perp\sin\beta",
       r"$\tau_z$ is the signed component of torque along the fixed axis.",
       where=[(r"\hat{\mathbf z}", "unit vector along the axle; choose its direction so clockwise rotation in this story is positive"), (r"\mathbf r", "position from an origin on the axle to the point where the force acts"),
              (r"\mathbf r_\perp", "part of the position vector perpendicular to the axle"), (r"\mathbf F_\perp", "part of the force perpendicular to the axle"),
              (r"\beta", r"signed angle from $\mathbf r_\perp$ to $\mathbf F_\perp$, positive when the right-hand rule points along $\hat{\mathbf z}$"), (r"\tau_z", "signed torque component along the axle")],
       note=r"Unit: N m. Dimensions: $[\mathrm{ML^2T^{-2}}]$. For the story pull, $\tau_z=0.20\times25\times\sin90^\circ=5.0\ \mathrm{N\,m}$; a radial pull gives $0.20\times25\times\sin0^\circ=0$.", c=["components-effective-for-fixed-axis-rota-axis", "components-effective-for-fixed-axis-rota-force"]),
    P("fx-why", r"The bearings restrict the axle's motion: their forces keep its direction fixed against the turning effect of a perpendicular torque. A force along the axle is called an axial force. For axial torque, use the parts of the force and position that lie perpendicular to the axle:", c=["components-effective-for-fixed-axis-rota-axis"]),
    L("fx-effective-parts", [r"A force parallel to the axle gives torque perpendicular to it, so its axial torque is zero.",
                              r"A position component along the axle also gives torque perpendicular to it.",
                              r"Use the perpendicular-to-axis parts of both vectors to find the torque that turns the wheel about its axle."],
      title="Keep the parts that turn about this axis", c=["components-effective-for-fixed-axis-rota-force"]),
    CORE(TRAP("fx-trap", r"A nonzero force does not always produce rotation about the axle. A force along the axle or a radial force at the rim has zero axial torque, even though the force itself is not zero.",
              "A force can be nonzero while its torque about the fixed axis is zero.", c=["components-effective-for-fixed-axis-rota-axis", "components-effective-for-fixed-axis-rota-force"])),
    TIP("fx-tip", r"Mark the axle and choose a positive turning direction. Resolve position and force into parts perpendicular to the axle, find the signed axial torque, then add all external axial torques with their signs."),
    CHK("fx-check", [
        (r"A $25\ \mathrm N$ force acts radially at the $0.20\ \mathrm m$ rim. Its axial torque is", [r"$5.0\ \mathrm{N\,m}$", "$0$", r"$125\ \mathrm{N\,m}$", r"$0.20\ \mathrm{N\,m}$"], 1,
         r"The radial force is parallel to the radius, so $\beta=0$ and $\tau_z=RF\sin0=0$. $5.0$ ignores the angle; $125$ comes from dividing force by radius instead of multiplying; $0.20$ uses only the distance."),
        (r"An axial force acts at the rim while the axle is held fixed. What follows?", [r"It must produce axial torque $FR$.", "It has zero total torque about every point.", "It necessarily turns the axle away from its direction.", "Its torque has no component along the axle."], 3,
         r"The force is parallel to the axle, so its torque is perpendicular to the axle. $FR$ is the torque for a tangential force, not a force along the axle. Zero axial torque does not mean zero torque vector; the bearings keep the axis fixed."),
    ], explain=(r"Why do we keep only axial torque in a fixed-axis problem?", ["Only its axial component changes rotation about the axle.", "A perpendicular torque tends to redirect the axle.", "Constraint forces keep the axle fixed.", "Axial force and axial position components do not contribute to axial torque."]), c=["components-effective-for-fixed-axis-rota-axis"]),
]


work_energy = [
    P("we-predict", r"Pull the same cord through $2.0\ \mathrm m$. The rim moves with the cord. **Predict first:** is the work $25\times2.0\ \mathrm J$, or must it be found in a completely different way because the wheel turns?", c=["work-power-and-energy-in-rotational-moti-work"]),
    D("we-definition", "Instantaneous power", r"Instantaneous power is the rate of doing work at one particular moment: $P=dW/dt$.",
      latex=r"P=\frac{dW}{dt}", quick=r"Instantaneous power is the rate of doing work at a particular moment.", c=["work-power-and-energy-in-rotational-moti-power"]),
    P("we-geometry", r"A rigid body keeps the distances between its particles fixed. Look at one particle in the wheel's cross-section. The {{phy11-06-fig-6-30.axes|$x'$–$y'$ plane through $C$}} is perpendicular to the axle. The particle moves from {{phy11-06-fig-6-30.points|$P_1$ to $P'_1$}} along {{phy11-06-fig-6-30.curve-1|a circular path}} with {{phy11-06-fig-6-30.vector-1|radius $\mathbf{CP}_1$}} of length $r_1$; {{phy11-06-fig-6-30.vector-2|the force $\mathbf F_1$}} lies in that plane. The angle $\theta$ gives the angular position of $CP_1$ measured from the $x'$ axis. In time $\Delta t$ the angular displacement is $d\theta=\angle P_1CP'_1$. A tangent is the direction along the circle at a point, perpendicular to its radius; the small tangent displacement has length $ds_1=r_1d\theta$. The angles $\phi_1$ and $\alpha_1$ are between the force and tangent, and force and effective radius, respectively; for the shown acute angles, $\phi_1+\alpha_1=90^\circ$.", c=["work-power-and-energy-in-rotational-moti-work"]),
    F("phy11-06-fig-6-30", "vector_diagram", FIG_630, r"One particle moves tangentially through $ds_1=r_1d\theta$ while the body turns through $d\theta$.", c=["work-power-and-energy-in-rotational-moti-work"]),
    DER("we-derivation", "Work done by torque", r"$dW_1=\mathbf F_1\cdot d\mathbf s_1;\quad ds_1=r_1d\theta;\quad \phi_1+\alpha_1=90^\circ$",
         [(r"dW_1=\mathbf F_1\cdot d\mathbf s_1=F_1ds_1\cos\phi_1", "The dot product uses the part of the force along the displacement."),
         (r"=F_1r_1d\theta\sin\alpha_1", "The displacement is a circular arc, and the two shown angles are complementary."),
         (r"\tau_{1z}=(\mathbf{CP}_1\times\mathbf F_1)_z=r_1F_1\sin\alpha_1", "This is the signed torque from the effective radius in the chosen turning direction."),
         (r"\therefore\ dW_1=\tau_{1z}d\theta", "Substitute the torque expression into the work."),
         (r"\mathbf{OP}_1=\mathbf{OC}+\mathbf{CP}_1", "The position vector splits into an axial part and a part in the cross-sectional plane."),
         (r"(\mathbf{OC}\times\mathbf F_1)_z=0", r"The axial vector $\mathbf{OC}$ crossed with an in-plane force has no axial component."),
         (r"dW=\sum_i\tau_{iz}d\theta=\tau_zd\theta,\qquad \tau_z=\sum_i\tau_{iz}", "Every particle of a rigid body has the same $d\theta$, so the signed external axial torques add.")],
        r"dW=\tau_zd\theta", r"Net external axial torque does differential work $dW=\tau_zd\theta$.", c=["work-power-and-energy-in-rotational-moti-work"]),
    P("we-differential-note", r"The table prints $W=\tau\,d\theta$; the differential work is $dW=\tau\,d\theta$.", c=["work-power-and-energy-in-rotational-moti-work"]),
    FX("we-formulas", "Work, power and rotational kinetic energy", r"dW=\tau_zd\theta;\quad W=\tau_z\Delta\theta\ (\tau_z\text{ constant});\quad P=\frac{dW}{dt}=\tau_z\omega;\quad K=\frac12I\omega^2",
       r"$dW=\tau_zd\theta$; $P=\tau_z\omega$; $K=\frac12I\omega^2$.",
       where=[(r"dW, W", r"differential work and work; joules, $[\mathrm{ML^2T^{-2}}]$"), (r"\tau_z", "signed net external torque along the fixed axis; N m"),
              (r"d\theta, \Delta\theta", "small and total signed angular displacement; radians"), (r"P", r"instantaneous power; watts, $[\mathrm{ML^2T^{-3}}]$"),
              (r"\omega=d\theta/dt", r"signed angular velocity; rad/s, $[\mathrm{T^{-1}}]$"), (r"t", "time in seconds"),
              (r"K", r"rotational kinetic energy; joules, $[\mathrm{ML^2T^{-2}}]$"),
              (r"I", r"moment of inertia about the fixed axis; kg m$^2$, $[\mathrm{ML^2}]$")],
       note=r"The general work relation is differential. Multiply by the angle change only for constant torque. A resisting torque can do negative work.", c=["work-power-and-energy-in-rotational-moti-work", "work-power-and-energy-in-rotational-moti-power", "work-power-and-energy-in-rotational-moti-energy"]),
    CARDS("we-work-cards", "Same work, two routes", [
        {"title": "Pulling the cord", "tone": "blue", "latex": [r"W=Fs", r"=25\times2.0"], "result": r"$50\ \mathrm J$"},
        {"title": "Turning the wheel", "tone": "green", "latex": [r"\theta=s/R=2.0/0.20=10\ \mathrm{rad}", r"\tau=FR=25\times0.20=5.0\ \mathrm{N\,m}", r"W=\tau\theta=5.0\times10"], "result": r"$50\ \mathrm J$"},
    ], caption=r"Both routes agree: the pull and the rim’s displacement point the same way. The same point of contact moves along the pull, so both calculations give the same work.", c=["work-power-and-energy-in-rotational-moti-work"]),
    P("we-power-example", r"At one instant in the same run, let $\omega=4.0\ \mathrm{rad\,s^{-1}}$. Then $P=\tau_z\omega=5.0\times4.0=20\ \mathrm W$. The rim speed is $v=R\omega=0.20\times4.0=0.80\ \mathrm{m\,s^{-1}}$, so the straight-line expression gives $Fv=25\times0.80=20\ \mathrm W$ too.", c=["work-power-and-energy-in-rotational-moti-power"]),
    P("we-table-intro", r"{{phy11-06-table-6-2.head|Compare the linear and rotational quantities}}. Correspondence suggests a formula, but the dynamical derivation establishes it. Compare {{phy11-06-table-6-2.row-1|$x$ with $\theta$}}, {{phy11-06-table-6-2.row-2|$v=dx/dt$ with $\omega=d\theta/dt$}}, {{phy11-06-table-6-2.row-3|$a=dv/dt$ with $\alpha=d\omega/dt$}}, {{phy11-06-table-6-2.row-4|$M$ with $I$}}, {{phy11-06-table-6-2.row-5|$F=Ma$ with $\tau=I\alpha$}}, {{phy11-06-table-6-2.row-6|$dW=Fds$ with $dW=\tau d\theta$}}, {{phy11-06-table-6-2.row-7|$K=Mv^2/2$ with $K=I\omega^2/2$}}, {{phy11-06-table-6-2.row-8|$P=Fv$ with $P=\tau\omega$}}, and {{phy11-06-table-6-2.row-9|$p=Mv$ with $L=I\omega$}}. Here $x$ and $s$ are position and displacement along a line; $v$, $a$, $p$, $M$ and $F$ are velocity, acceleration, momentum, mass and force; $L$ is axial angular momentum. Momentum $p$ has units $\mathrm{kg\,m\,s^{-1}}$ and dimensions $[\mathrm{MLT^{-1}}]$; $L$ has units $\mathrm{kg\,m^2\,s^{-1}}$ and dimensions $[\mathrm{ML^2T^{-1}}]$. The linear work and power formulas shown apply when force is along the motion.", c=["work-power-and-energy-in-rotational-moti-work", "work-power-and-energy-in-rotational-moti-energy"]),
    F("phy11-06-table-6-2", "table", TABLE_62, "Table 6.2: compare each linear quantity with its fixed-axis rotational analogue.", c=["work-power-and-energy-in-rotational-moti-work", "work-power-and-energy-in-rotational-moti-energy"]),
    L("we-solve", ["Choose the axis and positive rotation.", "Find the signed net external axial torque and angular displacement.", r"Use $dW=\tau_zd\theta$, or $W=\tau_z\Delta\theta$ for constant torque.", r"For instantaneous power, use $P=\tau_z\omega$ at the requested instant; check joules for work and watts for power."],
      title="How to use work and power", c=["work-power-and-energy-in-rotational-moti-work", "work-power-and-energy-in-rotational-moti-power"]),
    CORE(TRAP("we-trap", r"Do not use $W=\tau\theta$ unchanged when torque varies. Add the small signed contributions $dW=\tau_zd\theta$ over the turn. For constant torque, this becomes $W=\tau_z\Delta\theta$.",
              r"For changing torque, add $\tau_zd\theta$; constant torque gives $W=\tau_z\Delta\theta$.", c=["work-power-and-energy-in-rotational-moti-work"])),
    CHK("we-check", [
        (r"The story's steady pull unwinds $2.0\ \mathrm m$. What is the work?", [r"$5\ \mathrm J$", r"$10\ \mathrm J$", r"$50\ \mathrm J$", r"$125\ \mathrm J$"], 2,
         r"$W=Fs=25\times2.0=50\ \mathrm J$. $5$ is the torque alone; $10$ is the angular displacement alone; $125$ divides force by radius and omits displacement."),
        (r"At $\omega=4.0\ \mathrm{rad\,s^{-1}}$, the story wheel's instantaneous power is", [r"$20\ \mathrm W$", r"$50\ \mathrm W$", r"$5\ \mathrm W$", r"$125\ \mathrm W$"], 0,
         r"$P=\tau_z\omega=5.0\times4.0=20\ \mathrm W$. $50$ J is total work after $2.0$ m, $5$ is torque, and $125$ uses $F/R$ with the wrong dimensions."),
    ], explain=(r"Why is $dW=\tau_zd\theta$ for a rigid body?", [r"Each particle's tangent displacement is $r_i d\theta$.", "Only the force component along that displacement does work.", r"Each particle has $dW_i=\tau_{iz}d\theta$.", "All particles share the same angular displacement, so signed torques add."]), c=["work-power-and-energy-in-rotational-moti-work"]),
]


rotational_law = [
    P("dyn-predict", r"The same flywheel starts from rest. **Predict first:** does pulling harder make its angular speed rise faster? What if the wheel has twice the mass but the same shape and radius? Moment of inertia measures how the mass is distributed about the axis and how strongly the wheel resists angular acceleration.", c=["torque-and-angular-acceleration-tau-i-al-law"]),
    D("dyn-definition", "Newton's second law for rotational motion about a fixed axis", r"The angular acceleration is directly proportional to the applied torque and is inversely proportional to the moment of inertia of the body.",
      latex=r"\alpha\propto\tau_z,\qquad \alpha\propto\frac1I", quick=r"For fixed $I$, angular acceleration is net axial torque divided by $I$.", c=["torque-and-angular-acceleration-tau-i-al-law"]),
    DER("dyn-derivation", "Derive the fixed-axis rotational law", r"$K=\frac12I\omega^2;\quad P=\tau_z\omega;\quad I\text{ constant}$",
        [(r"\frac{dK}{dt}=\frac{d}{dt}\left(\frac12I\omega^2\right)=I\omega\frac{d\omega}{dt}", r"The mass stays fixed, the body stays rigid, and the axis stays in the same place in the body, so $I$ is constant; differentiating $\omega^2$ gives $2\omega\,d\omega/dt$."),
         (r"=I\omega\alpha", r"Angular acceleration is $\alpha=d\omega/dt$."),
         (r"P=\tau_z\omega=\frac{dK}{dt}=I\omega\alpha", "A perfectly rigid body has no internal motion, and the frictionless axle takes no energy away; net external work increases rotational kinetic energy."),
         (r"\tau_z=I\alpha\qquad(\omega\ne0)", r"Cancel $\omega$ at a nonzero angular speed."),
         (r"\tau_z=I\alpha\quad\text{also at an instant of rest by continuity}", "As the wheel passes smoothly through rest, the same relation holds at that instant.")],
        r"\tau_z=I\alpha", r"For constant $I$, signed net axial torque equals $I\alpha$.", c=["torque-and-angular-acceleration-tau-i-al-law", "torque-and-angular-acceleration-tau-i-al-energy"]),
    FX("dyn-formula", "Torque and angular acceleration", r"\tau_z=I\alpha;\qquad \alpha=\frac{d\omega}{dt}",
       r"$\alpha=\tau_z/I$ for a fixed $I$.",
       where=[(r"\tau_z", r"signed net external torque along the fixed axis; N m, $[\mathrm{ML^2T^{-2}}]$"),
              (r"I", r"moment of inertia about that axis; kg m$^2$, $[\mathrm{ML^2}]$"),
              (r"\alpha", r"angular acceleration; rad/s$^2$, $[\mathrm{T^{-2}}]$"),
              (r"\omega", "angular velocity; rad/s"), (r"t", "time; seconds")],
       note=r"Like $F_{\rm net}=Ma$, torque produces angular acceleration and $I$ resists it. In the story, $I=MR^2/2=20(0.20)^2/2=0.40\ \mathrm{kg\,m^2}$, $\tau_z=FR=25(0.20)=5.0\ \mathrm{N\,m}$, and $\alpha=5.0/0.40=12.5\ \mathrm{rad\,s^{-2}}$.", c=["torque-and-angular-acceleration-tau-i-al-law"]),
    P("dyn-flywheel-description", r"A flywheel is a wheel used to store rotational energy. The story wheel is a uniform-disc model of mass $20\ \mathrm{kg}$ and radius $0.20\ \mathrm m$. A cord whose mass is small enough to ignore is pulled tangentially with $25\ \mathrm N$. Its horizontal axle is held by bearings that exert no resisting friction torque. The wheel starts from rest, and $2.0\ \mathrm m$ of cord unwinds without slipping. Clockwise is positive. Mass and radius alone do not fix a general flywheel's moment of inertia; for this disc use $I=MR^2/2$. The {{phy11-06-fig-6-31.wheel|flywheel}} turns about its central axle as the {{phy11-06-fig-6-31.cord|cord}} is pulled.", c=["torque-and-angular-acceleration-tau-i-al-law", "torque-and-angular-acceleration-tau-i-al-energy"]),
    {"id": "blk-phy11-06-fig-6-31", "type": "figure", "level": "core", "fig_id": "phy11-06-fig-6-31", "tool": "flywheel", "params": FLYWHEEL,
     "caption": "Story wheel: $M=20$ kg, $R=0.20$ m, $F=25$ N, and $s=2.0$ m. Compare the moment of inertia, torque, acceleration and energy.",
     "presets": [
         {"label": "Story", "values": {"M": 20, "F": 25}},
         {"label": "Double pull", "values": {"M": 20, "F": 50}},
         {"label": "Double mass", "values": {"M": 40, "F": 25}},
         {"label": "10 N pull", "values": {"M": 20, "F": 10}},
     ], "cards": True, "concepts": ["torque-and-angular-acceleration-tau-i-al-law", "torque-and-angular-acceleration-tau-i-al-energy"]},
    P("dyn-lab-readout", r"Keep $R=0.20\ \mathrm m$ and $s=2.0\ \mathrm m$. Compare the live values of $I$, $\tau_z$ and $\alpha$: doubling the pull doubles torque and angular acceleration; doubling the disc mass doubles $I$ and halves the acceleration.", c=["torque-and-angular-acceleration-tau-i-al-law", "torque-and-angular-acceleration-tau-i-al-energy"]),
    L("dyn-solve", ["Identify the external torque and the fixed axis.", "Calculate $I$ from the stated mass distribution and axis.", r"Find $\alpha=\tau_z/I$.", r"Relate cord length and angle by $s=R\theta$ when the cord does not slip.", "Use work or constant-angular-acceleration kinematics, then check energy and units."],
      title="How to solve a fixed-axis dynamics question", c=["torque-and-angular-acceleration-tau-i-al-law"]),
    CORE(TRAP("dyn-trap-mass", r"At fixed torque, doubling a disc's mass while keeping its radius and shape doubles $I$, so $\alpha$ halves: $12.5\to6.25\ \mathrm{rad\,s^{-2}}$. It does not double.",
              r"At fixed torque, doubling $I$ halves $\alpha$.", c=["torque-and-angular-acceleration-tau-i-al-law"])),
    TRAP("dyn-trap-disc", r"Do not use $I=MR^2/2$ for every wheel. That formula is for a uniform disc about its central axis. Other mass distributions have different moments of inertia.",
         "Use the moment of inertia for the stated mass distribution and axis.", c=["torque-and-angular-acceleration-tau-i-al-law"]),
    SEE(EX("dyn-example-612", r"(Example 6.12) A cord of negligible mass is wound around the rim of a $20\ \mathrm{kg}$ flywheel of radius $20\ \mathrm{cm}$. A steady $25\ \mathrm N$ pull is applied. Its horizontal axle has frictionless bearings, and it starts from rest. Find (a) angular acceleration, (b) work done as $2.0\ \mathrm m$ of cord unwinds, (c) kinetic energy at this point, and (d) compare the answers.", [
        r"**Which rule?** Use $\tau_z=I\alpha$, $W=Fs$, $\omega^2=\omega_0^2+2\alpha\theta$, $K=\frac12I\omega^2$, and the uniform-disc formula $I=MR^2/2$. Take clockwise as positive.",
        r"Convert $R=20\ \mathrm{cm}=0.20\ \mathrm m$. The pull gives $\tau_z=FR=25\times0.20=5.0\ \mathrm{N\,m}$. The disc inertia is $I=20(0.20)^2/2=0.40\ \mathrm{kg\,m^2}$, so $\alpha=5.0/0.40=12.5\ \mathrm{rad\,s^{-2}}$.",
        r"The work is $W=Fs=25\times2.0=50\ \mathrm J$. Since the cord does not slip, $\theta=s/R=2.0/0.20=10\ \mathrm{rad}$; also $W=\tau_z\theta=5.0\times10=50\ \mathrm J$.",
        r"From rest, $\omega_0=0$ and $\omega^2=0^2+2(12.5)(10)=250\ \mathrm{rad^2\,s^{-2}}$. Thus $\omega=\sqrt{250}\approx15.81\ \mathrm{rad\,s^{-1}}$ and $K=\frac12(0.40)(250)=50\ \mathrm J$.",
        r"At this final instant, $P=\tau_z\omega=5.0\sqrt{250}\approx79.06\ \mathrm W$.",
        r"**Check:** the work and kinetic-energy gain are both $50\ \mathrm J$, as expected with a frictionless axle. Also $\tau_z/I$ has units $\mathrm{s^{-2}}$, or $\mathrm{rad\,s^{-2}}$ when expressed as angular acceleration."], c=["torque-and-angular-acceleration-tau-i-al-law", "torque-and-angular-acceleration-tau-i-al-energy"]),
        {"type": "spot_mistake", "label": "Spot the mistake: the inertia", "data": {
            "title": "Find the incorrect moment of inertia", "problem": r"Use $M=20\ \mathrm{kg}$, $R=0.20\ \mathrm m$, $F=25\ \mathrm N$ and the disc formula.",
            "lines": [r"$I=MR^2/2$", r"$I=20\times0.20/2=2.0\ \mathrm{kg\,m^2}$", r"$\tau=25\times0.20=5.0\ \mathrm{N\,m}$", r"$\alpha=5.0/2.0=2.5\ \mathrm{rad\,s^{-2}}$"],
            "wrong": 1, "why": "The radius must be squared.", "fix": r"$I=20(0.20)^2/2=0.40\ \mathrm{kg\,m^2}$ and $\alpha=5.0/0.40=12.5\ \mathrm{rad\,s^{-2}}$."}}),
    CHK("dyn-check", [
        (r"The same $20\ \mathrm{kg}$ disc receives a $50\ \mathrm N$ tangential pull at the same radius. Its angular acceleration is", [r"$6.25\ \mathrm{rad\,s^{-2}}$", r"$12.5\ \mathrm{rad\,s^{-2}}$", r"$50\ \mathrm{rad\,s^{-2}}$", r"$25\ \mathrm{rad\,s^{-2}}$"], 3,
         r"The torque doubles to $10\ \mathrm{N\,m}$ while $I=0.40\ \mathrm{kg\,m^2}$, so $\alpha=10/0.40=25\ \mathrm{rad\,s^{-2}}$. $6.25$ halves instead; $12.5$ ignores the larger torque; $50$ mistakes force for acceleration."),
        (r"For the original wheel, what is the gain in kinetic energy after $2.0\ \mathrm m$ of cord unwinds?", [r"$5\ \mathrm J$", r"$50\ \mathrm J$", r"$25\ \mathrm J$", r"$125\ \mathrm J$"], 1,
         r"The pull does $W=Fs=25\times2.0=50\ \mathrm J$. With no friction loss this is the kinetic-energy gain. $5$ is torque, $25$ omits displacement, and $125$ divides force by radius."),
    ], explain=(r"Derive the fixed-axis law from the energy rate.", [r"For fixed $I$, $dK/dt=I\omega\alpha$.", r"The power supplied is $P=\tau_z\omega$.", r"Equate the rates and cancel nonzero $\omega$ to get $\tau_z=I\alpha$.", "At an instant of rest, the smooth law follows by continuity." ]), c=["torque-and-angular-acceleration-tau-i-al-law", "torque-and-angular-acceleration-tau-i-al-energy"]),
]


CONCEPTS = {
    "components-effective-for-fixed-axis-rota-axis": con("fx-definition", "Effective torque along the axis", "Only the torque component along the fixed axle changes rotation about it."),
    "components-effective-for-fixed-axis-rota-force": con("fx-formula", "Effective force and position components", "Use only parts perpendicular to the axle to find axial torque."),
    "work-power-and-energy-in-rotational-moti-work": con("we-derivation", "Work by axial torque", r"$dW=\tau_zd\theta$; for constant torque, $W=\tau_z\Delta\theta$."),
    "work-power-and-energy-in-rotational-moti-power": con("we-formulas", "Instantaneous rotational power", r"$P=\tau_z\omega$."),
    "work-power-and-energy-in-rotational-moti-energy": con("we-formulas", "Rotational kinetic energy", r"$K=\frac12I\omega^2$."),
    "torque-and-angular-acceleration-tau-i-al-law": con("dyn-formula", "Fixed-axis rotational dynamics", r"For constant $I$, $\tau_z=I\alpha$."),
    "torque-and-angular-acceleration-tau-i-al-energy": con("dyn-derivation", "Work becomes rotational kinetic energy", "With no friction loss, external work equals the gain in rotational kinetic energy."),
}

RECAP = [
    r"Only the torque component along the fixed axis changes rotation about that axis; bearings constrain perpendicular effects.",
    r"For a particle, $dW=\tau_zd\theta$; for constant torque, $W=\tau_z\Delta\theta$.",
    r"Instantaneous rotational power is $P=\tau_z\omega$; rotational kinetic energy is $K=\frac12I\omega^2$.",
    r"For fixed $I$, $\tau_z=I\alpha$, with $\alpha=d\omega/dt$.",
    r"For the story disc, $I=0.40\ \mathrm{kg\,m^2}$, $\tau_z=5.0\ \mathrm{N\,m}$, and $\alpha=12.5\ \mathrm{rad\,s^{-2}}$.",
    r"After $2.0\ \mathrm m$ unwinds, $W=K=50\ \mathrm J$ and $\omega\approx15.81\ \mathrm{rad\,s^{-1}}$.",
]

order = ["components-effective-for-fixed-axis-rota", "work-power-and-energy-in-rotational-moti", "torque-and-angular-acceleration-tau-i-al"]
BLOCKS = {
    "components-effective-for-fixed-axis-rota": components,
    "work-power-and-energy-in-rotational-moti": work_energy,
    "torque-and-angular-acceleration-tau-i-al": rotational_law,
}
NOTE = note("6.11", TOPIC_ID, "Dynamics of rotational motion about a fixed axis",
            [sub(key, SUBTOPICS[key][0], SUBTOPICS[key][1], BLOCKS[key]) for key in order], CONCEPTS, RECAP)
NOTE["author"] = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
