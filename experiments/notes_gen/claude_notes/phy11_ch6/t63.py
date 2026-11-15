"""6.3 Motion of centre of mass, written to the teacher plan."""
from build import *

TOPIC = {"id": "266519c3-1533-4f50-9222-ee293e260c49", "number": "6.3", "name": "Motion of centre of mass"}
SUB = {
    "velocity-and-acceleration-of-centre-of-m": (
        "efa86130-f0a0-4c48-9991-c91d5d87d41b", "Velocity and Acceleration of Centre of Mass"),
    "newton-s-second-law-for-system-of-partic": (
        "ef14e87c-1675-42c2-b741-c8232d824ca0", "Newton's Second Law for System of Particles"),
}

STORY = {
    "M": 5.0, "m": 2.5, "v0": 20.0, "theta": 55.0, "g": 9.8,
    "tb_fraction": 0.55,
    "vx": 11.4715, "vy": 16.3830, "T": 3.34348, "tb": 1.83891,
    "X": 21.0951, "Y": 13.5571, "Vx": 11.4715, "Vy": -1.63830,
    "v1x": 17.4715, "v2x": 5.4715,
}

SNAPSHOT = {"tool": "panels", "fig_id": "cm-snapshots", "params": {
    "columns": 1, "letters": False, "panels": [
        {"tool": "centre_of_mass", "params": {"masses": [
            {"at": 21.0951, "m": 2.5, "label": "1"}, {"at": 21.0951, "m": 2.5, "label": "2"}], "line": True, "cm_label": "C"},
         "caption": "Just at the burst"},
        {"tool": "centre_of_mass", "params": {"masses": [
            {"at": 22.8423, "m": 2.5, "label": "1"}, {"at": 21.6423, "m": 2.5, "label": "2"}], "line": True, "cm_label": "C"},
         "caption": "0.1 s later"},
    ]}}

PROJECTILE_PRESETS = [
    {"label": "Story: 55°", "values": {"v0": 20, "theta": 55}},
    {"label": "Flatter: 30°", "values": {"v0": 20, "theta": 30}},
    {"label": "45°", "values": {"v0": 20, "theta": 45}},
    {"label": "Steeper: 60°", "values": {"v0": 20, "theta": 60}},
]

FADED_REVERSE = {"type": "faded", "label": "Your turn: reverse the horizontal kick", "data": {
    "title": "Swap the two equal-mass fragments",
    "problem": r"At the same burst, particle 1 has $v_{1x}=5.4715\ \mathrm{m/s}$ and particle 2 has $v_{2x}=17.4715\ \mathrm{m/s}$. Both have mass $2.5\ \mathrm{kg}$. Find $V_x$.",
    "steps": [
        {"show": r"$M=2.5+2.5=5\ \mathrm{kg}$", "say": "Add the two fragment masses."},
        {"show": r"$V_x=\dfrac{m_1v_{1x}+m_2v_{2x}}{M}$", "say": "Use the mass-weighted average.",
         "ask": {"prompt": r"What expression gives $V_x$?", "choices": [
             r"$\dfrac{2.5(5.4715)+2.5(17.4715)}{5}$", r"$5.4715+17.4715$", r"$17.4715-5.4715$", r"$\dfrac{5.4715+17.4715}{5}$"],
             "answer": 0, "why": ["", "This adds without dividing by total mass.", "This subtracts the velocities.", "This leaves out the mass factors and divides an unweighted sum by mass."]}},
        {"show": r"$V_x=\dfrac{13.67875+43.67875}{5}=\dfrac{57.3575}{5}=11.4715\ \mathrm{m/s}$", "say": "Swapping equal-mass labels changes no weighted sum."},
    ],
    "result": r"$V_x=11.4715\ \mathrm{m/s}$"}}

SPOT_INTERNAL = {"type": "spot_mistake", "label": "Spot the mistake: a force counted twice", "data": {
    "title": "Find the first wrong line",
    "problem": r"A $5\ \mathrm{kg}$ shell bursts into two pieces in flight. Each piece has weight $24.5\ \mathrm N$. An internal force of $100\ \mathrm N$ upward acts on piece 1; its partner acts on piece 2. Take up as positive.",
    "lines": [r"$F_{g,\mathrm{total}}=-24.5-24.5=-49\ \mathrm N$",
              r"$F_{\mathrm{internal,total}}=100-100=0\ \mathrm N$",
              r"$F_{\mathrm{ext}}=-49+100=51\ \mathrm N$",
              r"$A_y=51/5=10.2\ \mathrm{m/s^2}$"],
    "wrong": 2,
    "why": r"The $100\ \mathrm N$ force is internal, so it is not part of $F_{\mathrm{ext}}$.",
    "fix": r"The internal pair sums to zero and is omitted from the system force: $F_{\mathrm{ext}}=-49\ \mathrm N$, so $A_y=-49/5=-9.8\ \mathrm{m/s^2}$. The last line inherits the earlier error."}}

velocity_acceleration = [
    P("cm-p1", r"A $5\ \mathrm{kg}$ shell flies to the right, then splits into two equal $2.5\ \mathrm{kg}$ pieces. The shell leaves level ground at $20\ \mathrm{m/s}$, at $55^\circ$ above the horizontal; take $g=9.8\ \mathrm{m/s^2}$ and ignore air resistance. It bursts at $0.55$ of its unbroken flight time, giving the two equal pieces horizontal velocity changes of $+6$ and $-6\ \mathrm{m/s}$. Take right and up as positive. **Predict first:** is the centre of mass at the faster piece, or halfway between them? Does it move at that piece's speed?", c=["velocity-and-acceleration-of-centre-of-m-position", "velocity-and-acceleration-of-centre-of-m-weighted-motion"]),
    P("cm-p2", r"At the burst, {{cm-snapshots-a.masses|the two equal masses}} are still at the same position and {{cm-snapshots-a.cm|their centre of mass}} is there too. A short time later {{cm-snapshots-b.masses|their positions differ}}, while {{cm-snapshots-b.cm|the centre of mass}} stays between them. A particle is a body treated as a point with mass. The centre of mass is the position found by multiplying each particle's position by its mass, adding those results, and dividing by the total mass. A mass-weighted average uses that same multiply, add, and divide process for any quantity. A component is a signed part along one chosen axis.", c=["velocity-and-acceleration-of-centre-of-m-position"]),
    CONTRAST("cm-ct1", "The centre stays between the fragments", SNAPSHOT,
        [{"title": "At the burst", "tone": "blue", "facts": [
            ["two masses", r"$m_1=m_2=2.5\ \mathrm{kg}$"], ["positions", r"$x_1=x_2=21.0951\ \mathrm m$"],
            ["centre of mass", r"$X=21.0951\ \mathrm m$"]]},
         {"title": "0.1 s later", "tone": "green", "facts": [
            ["fragment positions", r"$x_1=22.8423\ \mathrm m$, $x_2=21.6423\ \mathrm m$"],
            ["centre of mass", r"$X=22.2423\ \mathrm m$"]]}],
        r"The centre lies between the pieces. Its horizontal displacement is $1.14715\ \mathrm m$ in $0.1\ \mathrm s$, so its horizontal velocity is $11.4715\ \mathrm{m/s}$. The snapshots are a horizontal projection: both pieces have the same changing vertical motion under gravity.", c=["velocity-and-acceleration-of-centre-of-m-position", "velocity-and-acceleration-of-centre-of-m-weighted-motion"]),
 
    D("cm-d1", "Velocity of the centre of mass", r"$\mathbf V=\mathrm d\mathbf R/\mathrm dt$ is the velocity of the centre of mass.",
      latex=r"\mathbf V=\frac{\mathrm d\mathbf R}{\mathrm dt}", quick=r"Centre-of-mass velocity is $\mathrm d\mathbf R/\mathrm dt$.", c=["velocity-and-acceleration-of-centre-of-m-derivatives"]),
    D("cm-d2", "Acceleration of the centre of mass", r"$\mathbf A=\mathrm d\mathbf V/\mathrm dt$ is the acceleration of the centre of mass of the system of particles.",
      latex=r"\mathbf A=\frac{\mathrm d\mathbf V}{\mathrm dt}", quick=r"Centre-of-mass acceleration is $\mathrm d\mathbf V/\mathrm dt$.", c=["velocity-and-acceleration-of-centre-of-m-derivatives"]),
    P("cm-p3", r"Velocity tells how fast position changes at an instant; acceleration tells how fast velocity changes at an instant. Differentiate means find the rate of change at that instant. The particles need not share one velocity or acceleration: the centre follows their mass-weighted motion.", c=["velocity-and-acceleration-of-centre-of-m-derivatives", "velocity-and-acceleration-of-centre-of-m-weighted-motion"]),
    FX("cm-f1", "Position of the centre of mass", r"M\mathbf R=\sum_{i=1}^{n}m_i\mathbf r_i=m_1\mathbf r_1+m_2\mathbf r_2+\cdots+m_n\mathbf r_n",
       r"$M\mathbf R=\sum_{i=1}^{n}m_i\mathbf r_i=m_1\mathbf r_1+\cdots+m_n\mathbf r_n$ (6.7)",
       where=[(r"n", "number of particles"), (r"i", "label for one particle"), (r"m_i", r"constant mass of particle $i$"),
              (r"\mathbf r_i", r"position of particle $i$ from a chosen origin"), (r"\mathbf R", "centre-of-mass position from that origin"),
              (r"M=\sum_i m_i", "total mass of the system")],
       note=r"Mass is in $\mathrm{kg}$; position is in $\mathrm m$. Each side has units $\mathrm{kg\,m}$ and dimensions $[ML]$.",
       c=["velocity-and-acceleration-of-centre-of-m-position", "velocity-and-acceleration-of-centre-of-m-weighted-motion"]),
    P("cm-p4", r"Each position is multiplied by its mass before the positions are added. This gives a heavier particle more influence on the centre. At the burst, both $2.5\ \mathrm{kg}$ pieces coincide at $\mathbf R=(21.0951,13.5571)\ \mathrm m$, so $5\mathbf R=(105.4757,67.7857)\ \mathrm{kg\,m}$ approximately, using the unrounded position. Equal masses at the same point put the centre there too.", c=["velocity-and-acceleration-of-centre-of-m-position"]),
    DER("cm-der", "From centre-of-mass position to velocity and acceleration", "Particle masses are constant; use one fixed origin.", [
        (r"M\mathbf R=\sum_i m_i\mathbf r_i", "Definition of the centre of mass."),
        (r"M\frac{\mathrm d\mathbf R}{\mathrm dt}=\sum_i m_i\frac{\mathrm d\mathbf r_i}{\mathrm dt}", "Differentiate; constant masses and total mass stay outside the derivative."),
        (r"M\mathbf V=\sum_i m_i\mathbf v_i=m_1\mathbf v_1+\cdots+m_n\mathbf v_n", r"Use $\mathbf v_i=\mathrm d\mathbf r_i/\mathrm dt$ and $\mathbf V=\mathrm d\mathbf R/\mathrm dt$; this is (6.8)."),
        (r"M\frac{\mathrm d\mathbf V}{\mathrm dt}=\sum_i m_i\frac{\mathrm d\mathbf v_i}{\mathrm dt}", "Differentiate again with constant masses."),
        (r"M\mathbf A=\sum_i m_i\mathbf a_i=m_1\mathbf a_1+\cdots+m_n\mathbf a_n", r"Use $\mathbf a_i=\mathrm d\mathbf v_i/\mathrm dt$ and $\mathbf A=\mathrm d\mathbf V/\mathrm dt$; this is (6.9).")],
        r"M\mathbf A=\sum_i m_i\mathbf a_i", "For constant masses, differentiate the position relation twice.", c=["velocity-and-acceleration-of-centre-of-m-derivatives"]),
    FX("cm-f2", "Mass-weighted velocity and acceleration", r"\mathbf V=\frac{\sum_i m_i\mathbf v_i}{M},\qquad \mathbf A=\frac{\sum_i m_i\mathbf a_i}{M}",
       r"$\mathbf V=\sum_i m_i\mathbf v_i/M$, $\mathbf A=\sum_i m_i\mathbf a_i/M$",
       where=[(r"m_i", r"mass of particle $i$"), (r"M=\sum_i m_i", "total mass"), (r"\mathbf v_i", r"velocity of particle $i$"),
              (r"\mathbf a_i", r"acceleration of particle $i$"), (r"\mathbf V", "centre-of-mass velocity"), (r"\mathbf A", "centre-of-mass acceleration"), (r"t", "time")],
       note=r"Velocity is in $\mathrm{m/s}$, dimensions $[LT^{-1}]$; acceleration is in $\mathrm{m/s^2}$, dimensions $[LT^{-2}]$. Add vector components with their signs.",
       c=["velocity-and-acceleration-of-centre-of-m-weighted-motion", "velocity-and-acceleration-of-centre-of-m-derivatives"]),
    CARDS("cm-cards", "Two weighted averages immediately after the burst", [
        {"title": "Horizontal velocity", "tone": "blue", "latex": [
            r"V_x=\frac{m_1v_{1x}+m_2v_{2x}}{M}", r"=\frac{2.5(17.4715)+2.5(5.4715)}{5}",
            r"=\frac{43.67875+13.67875}{5}"], "result": r"$11.4715\ \mathrm{m/s}$"},
        {"title": "Vertical acceleration", "tone": "red", "latex": [
            r"A_y=\frac{m_1a_{1y}+m_2a_{2y}}{M}", r"=\frac{2.5(-9.8)+2.5(-9.8)}{5}",
            r"=\frac{-24.5-24.5}{5}"], "result": r"$-9.8\ \mathrm{m/s^2}$"}],
        caption=r"Each fragment has mass $2.5\ \mathrm{kg}$. Also $V_y=-1.63830\ \mathrm{m/s}$ and $A_x=0$; these cards calculate components of the full motion.", c=["velocity-and-acceleration-of-centre-of-m-weighted-motion"]),
    L("cm-l1", [r"The heavier particle gets more weight in a mass-weighted average.", r"Add signed components, not speeds.",
                 r"Centre-of-mass velocity need not equal either particle's velocity.", r"Particle masses are constant in these differentiations."],
      title="Read the averages", c=["velocity-and-acceleration-of-centre-of-m-weighted-motion"]),
    CORE(TRAP("cm-tr1", r"Wrong: add $17.4715$ and $5.4715$ and call $22.9430\ \mathrm{m/s}$ the centre-of-mass velocity. Divide the mass-weighted sum by total mass; here the equal-mass average is $11.4715\ \mathrm{m/s}$.",
              "Divide the mass-weighted sum by total mass.", c=["velocity-and-acceleration-of-centre-of-m-weighted-motion"])),
    SEE(EX("cm-ex1", r"At the burst, find the centre-of-mass velocity of the two fragments.", [
        r"**Which rule?** Use $\mathbf V=\sum_i m_i\mathbf v_i/M$ for the signed velocity components.",
        r"Total mass: $M=2.5+2.5=5\ \mathrm{kg}$.",
        r"Horizontal: $V_x=[2.5(17.4715)+2.5(5.4715)]/5=11.4715\ \mathrm{m/s}$.",
        r"Vertical: $V_y=[2.5(-1.63830)+2.5(-1.63830)]/5=-1.63830\ \mathrm{m/s}$.",
        r"**Check:** $V_x$ is halfway between the two equal-mass horizontal velocities, and both vertical components agree."], c=["velocity-and-acceleration-of-centre-of-m-weighted-motion"]), FADED_REVERSE),
    CORE(TIP("cm-tip", r"Choose a common origin and positive directions. List each mass and signed velocity or acceleration component. Multiply by mass, add, divide by total mass, then check units and direction.")),
    CHK("cm-chk", [
        (r"Two equal-mass fragments have horizontal velocities $17.4715$ and $5.4715\ \mathrm{m/s}$. What is $V_x$?", [r"$22.9430\ \mathrm{m/s}$", r"$11.4715\ \mathrm{m/s}$", r"$6.0000\ \mathrm{m/s}$", r"$5.4715\ \mathrm{m/s}$"], 1,
         r"A is the equal-mass mean; B adds without averaging; C is half the difference; D follows only the slower piece."),
        (r"What permits $m_i$ to stay outside the time derivative?", ["All particles have equal velocities.", "The body must be rigid.", "No forces act.", "Each particle's mass is constant."], 3,
         r"A is not required; B is unnecessary because internal motion is allowed; C is not required; D makes $\mathrm dm_i/\mathrm dt=0$."),
    ], explain=("Starting with the centre-of-mass position, how do you obtain its velocity and acceleration?", [
        r"Start with $M\mathbf R=\sum_i m_i\mathbf r_i$.", "Particle masses are constant.",
        r"Differentiate once to get $M\mathbf V=\sum_i m_i\mathbf v_i$.",
        r"Differentiate again to get $M\mathbf A=\sum_i m_i\mathbf a_i$.", "Use one origin and add vector components." ]), c=["velocity-and-acceleration-of-centre-of-m-derivatives"]),
]

system_law = [
    P("ns-p1", r"The shell breaks apart in flight. **Predict first:** does the explosion throw its centre of mass off the path the intact shell would have followed, or does it stay on that path? Before the burst, the shell follows a {{phy11-06-fig-6-12.path|parabolic path}}, the curved flight under gravity. The {{phy11-06-fig-6-12.explosion|explosion}} makes the {{phy11-06-fig-6-12.fragments|fragments}} fly apart, but their {{phy11-06-fig-6-12.cm|centre of mass}} continues along {{phy11-06-fig-6-12.cm-path|the path the unbroken shell would have followed}} while all pieces are airborne.", c=["newton-s-second-law-for-system-of-partic-force-law", "newton-s-second-law-for-system-of-partic-scope"]),
    {"id": "blk-projectile-lab", "type": "figure", "level": "core", "fig_id": "phy11-06-fig-6-12", "tool": "projectile", "params": {"v0": 20, "theta": 55, "explode": {"at": 0.55}},
     "caption": "Play: the cross is the centre of mass calculated from the fragments; compare it with the unbroken shell's path.", "cards": True,
     "presets": PROJECTILE_PRESETS, "concepts": ["newton-s-second-law-for-system-of-partic-scope", "newton-s-second-law-for-system-of-partic-force-law"]},
    D("ns-d1", "Newton's second law for a system", r"The total mass of a system of particles times the acceleration of its centre of mass is the vector sum of all the forces acting on the system of particles.",
      latex=r"M\mathbf A=\sum_i\mathbf F_i", quick=r"$M\mathbf A$ equals the vector sum of all particle forces.", c=["newton-s-second-law-for-system-of-partic-force-law"]),
    DER("ns-der", "From particle forces to the system force", r"Start from $M\mathbf A=\sum_i m_i\mathbf a_i$.", [
        (r"\mathbf F_i=m_i\mathbf a_i", r"Newton's second law for particle $i$; $\mathbf F_i$ is its net force."),
        (r"M\mathbf A=\mathbf F_1+\cdots+\mathbf F_n=\sum_i\mathbf F_i", "Substitute each particle's net force; this is (6.10)."),
        (r"\sum_i\mathbf F_i=\sum_i\mathbf F_{i,\mathrm{ext}}+\sum_i\mathbf F_{i,\mathrm{int}}", "Separate forces from outside the system from forces between its particles."),
        (r"\sum_i\mathbf F_{i,\mathrm{int}}=0", "Internal forces occur in equal and opposite pairs by Newton's third law."),
        (r"M\mathbf A=\mathbf F_{\mathrm{ext}}", "Only the vector sum of external forces remains; this is (6.11).")],
        r"M\mathbf A=\mathbf F_{\mathrm{ext}}", r"Internal force pairs cancel; $M\mathbf A=\mathbf F_{\rm ext}$.", c=["newton-s-second-law-for-system-of-partic-force-law", "newton-s-second-law-for-system-of-partic-internal-forces"]),
    FX("ns-f1", "Centre-of-mass force law", r"M\mathbf A=\mathbf F_{\mathrm{ext}}",
       r"$M\mathbf A=\mathbf F_{\mathrm{ext}}$ (6.11)",
       where=[(r"M=\sum_i m_i", "total mass of the system, in kilograms"), (r"\mathbf A", "acceleration of the centre of mass, in metres per second squared"),
              (r"\mathbf F_{\mathrm{ext}}=\sum_i\mathbf F_{i,\mathrm{ext}}", "vector sum of all external forces, in newtons"),
              (r"\mathbf F_i", r"net force on particle $i$, including its external and internal forces"), (r"i", "particle index")],
       note=r"Force dimensions are $[MLT^{-2}]$; acceleration dimensions are $[LT^{-2}]$. Internal forces can accelerate their own particles, but each equal and opposite pair cancels in the system sum.", c=["newton-s-second-law-for-system-of-partic-force-law", "newton-s-second-law-for-system-of-partic-internal-forces"]),
    P("ns-p2", r"Gravity on the whole $5\ \mathrm{kg}$ shell is $(0,-49)\ \mathrm N$ both before and after the burst. The internal explosion forces cancel, so the centre of mass keeps its position and velocity at the burst and continues with the same downward acceleration along the original parabola.", c=["newton-s-second-law-for-system-of-partic-force-law", "newton-s-second-law-for-system-of-partic-internal-forces", "newton-s-second-law-for-system-of-partic-scope"]),
    D("ns-d2", "Centre of mass motion", r"The centre of mass of a system of particles moves as if all the mass of the system was concentrated at the centre of mass and all the external forces were applied at that point.",
      latex=r"M\mathbf A=\mathbf F_{\mathrm{ext}}\quad\text{at the centre of mass}",
      quick=r"The centre of mass moves as if total mass and external forces acted there.", c=["newton-s-second-law-for-system-of-partic-scope"]),
    P("ns-p3", r"The ‘as if’ rule gives the motion of the centre of mass. To find that motion, we need the external forces but not the internal forces. Net force means the vector sum of forces. External means exerted by something outside the chosen system; internal means one part of the system acting on another. A vector sum adds signed components with their directions.", c=["newton-s-second-law-for-system-of-partic-scope", "newton-s-second-law-for-system-of-partic-internal-forces"]),
    L("ns-l1", [r"A collection of particles may have all kinds of motion relative to one another.",
                 r"A rigid body has fixed distances between its parts. It may translate, meaning all its points move together without changing its orientation, or translate and rotate, meaning turn about an axis.",
                 r"In each case, $M\mathbf A=\mathbf F_{\mathrm{ext}}$ gives the translational component: the motion of the centre of mass.",
                 r"Earlier, extended bodies (bodies with size) were treated as particles, with rotation and/or internal motion assumed absent or negligible. The centre-of-mass law justifies that translation calculation even when those motions occur; a rotating body's full motion also includes rotation."],
      title="Where the law works", c=["newton-s-second-law-for-system-of-partic-scope"]),
    CORE(TRAP("ns-tr1", r"Wrong: “The explosion exerts huge forces, so it must change the centre-of-mass acceleration.” The explosion forces between fragments are internal and cancel in the total. Only net external force enters $M\mathbf A$.",
              "Internal forces change individual motion but cancel from the system force.", c=["newton-s-second-law-for-system-of-partic-internal-forces"])),
    CORE(TRAP("ns-tr2", r"Wrong: $\mathbf F_{\mathrm{ext}}=0$ means the centre of mass is at rest. It means $\mathbf A=0$, so its velocity stays constant; it may already be moving.",
              "Zero external force means constant centre-of-mass velocity, not necessarily rest.", c=["newton-s-second-law-for-system-of-partic-force-law"])),
    SEE(EX("ns-ex1", r"Find the centre-of-mass acceleration immediately after the shell explodes.", [
        r"**Which rule?** Use $\mathbf A=\mathbf F_{\mathrm{ext}}/M$ for the whole two-fragment system.",
        r"The fragment masses are $m_1=m_2=2.5\ \mathrm{kg}$, so $M=5\ \mathrm{kg}$.",
        r"Each weight is $(0,-2.5\times9.8)=(0,-24.5)\ \mathrm N$.",
        r"Add external forces: $\mathbf F_{\mathrm{ext}}=(0,-24.5)+(0,-24.5)=(0,-49)\ \mathrm N$.",
        r"Then $\mathbf A=(0,-49)/5=(0,-9.8)\ \mathrm{m/s^2}$.",
        r"**Check:** acceleration points down and has magnitude $g$; it matches the intact shell just before the burst."], c=["newton-s-second-law-for-system-of-partic-force-law"]), SPOT_INTERNAL),
    CORE(TIP("ns-tip", r"Draw the system boundary. List external forces on every piece with directions. Add their vectors; omit internal pairs from the system sum. Divide by total mass, then check acceleration's units and direction.")),
    CHK("ns-chk", [
        ("A shell explodes in the air, with gravity the only external force. What happens to its centre of mass while the fragments remain airborne?", [
            "It follows the fastest piece.", "It stops at the burst.", "It continues along the unbroken shell's parabola.", "It travels in a straight line."], 2,
         r"A mistakes one fragment for the centre; B assumes internal forces stop the total motion; C keeps the initial centre motion and external gravity; D forgets downward gravitational acceleration."),
        (r"The net external force on a moving system is zero. Which must be true?", [
            "Its centre of mass is at rest.", "Every particle is at rest.", "Its centre of mass accelerates because internal forces act.", "Its centre-of-mass velocity stays constant."], 3,
         r"A confuses zero acceleration with zero velocity; B follows from $M\mathbf A=0$; C ignores cancellation of internal force pairs; D ignores possible internal motion."),
    ], explain=("Why do the fragments' centre of mass and the intact shell follow the same path after the explosion?", [
        "Choose all fragments as the system.", "Explosion forces are internal and cancel in pairs.", "Total external gravity is unchanged.", "Position and velocity at the burst match the unbroken shell; the same downward acceleration gives the same airborne path."]), c=["newton-s-second-law-for-system-of-partic-scope", "newton-s-second-law-for-system-of-partic-force-law"]),
]

CONCEPTS = {
    "velocity-and-acceleration-of-centre-of-m-position": con("cm-f1", "Centre-of-mass position", r"Use $M\mathbf R=\sum_i m_i\mathbf r_i$ from one origin."),
    "velocity-and-acceleration-of-centre-of-m-weighted-motion": con("cm-f2", "Mass-weighted motion", "Multiply each signed vector component by its mass, add, then divide by total mass."),
    "velocity-and-acceleration-of-centre-of-m-derivatives": con("cm-der", "Centre-of-mass velocity and acceleration", r"Differentiate the position relation twice, keeping constant masses outside."),
     
    "newton-s-second-law-for-system-of-partic-force-law": con("ns-f1", "External-force law for the centre of mass", r"$M\mathbf A$ equals the net external force on the system."),
    "newton-s-second-law-for-system-of-partic-internal-forces": con("ns-der", "Internal and external forces", "Internal pairs cancel in the system sum; external forces remain."),
    "newton-s-second-law-for-system-of-partic-scope": con("ns-d2", "Centre-of-mass motion and scope", "For CM motion, treat total mass and external forces as acting at the centre; the law also covers systems with internal motion and rotation."),
     
     
}

RECAP = [
    r"$M\mathbf R=\sum_i m_i\mathbf r_i$; the centre of mass is a mass-weighted position from one origin.",
    r"For constant masses, $M\mathbf V=\sum_i m_i\mathbf v_i$ and $M\mathbf A=\sum_i m_i\mathbf a_i$ by differentiation.",
    r"Add signed vector components and divide by total mass to find centre-of-mass velocity or acceleration.",
    r"Internal force pairs cancel in the system sum, so $M\mathbf A=\mathbf F_{\mathrm{ext}}$.",
    r"The centre moves as if total mass and external forces acted there; internal forces are not needed to find its motion.",
    r"An airborne projectile's exploding fragments keep the same centre-of-mass path because external gravity is unchanged.",
]

order = ["velocity-and-acceleration-of-centre-of-m", "newton-s-second-law-for-system-of-partic"]
blocks = {order[0]: velocity_acceleration, order[1]: system_law}
NOTE = note("6.3", TOPIC["id"], TOPIC["name"], [sub(k, *SUB[k], blocks[k]) for k in order], CONCEPTS, RECAP)
NOTE["author"] = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
