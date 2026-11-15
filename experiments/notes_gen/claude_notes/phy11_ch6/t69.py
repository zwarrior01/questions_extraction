"""6.9 Moment of inertia, written to the teacher's v3 plan."""
from build import *

TOPIC = {"id": "c9832108-dbcb-46fb-9ee8-3165f8ee1f76", "number": "6.9", "name": "Moment of inertia"}
SUB = {
    "definition-physical-significance-and-rot": ("a638214e-6bb8-4f2a-b6bb-6d2dc6b6bcb3", "Definition, Physical Significance, and Rotational Kinetic Energy"),
    "moments-of-inertia-of-regular-bodies": ("1a7b23f0-ba75-4e73-94dc-46290c4f09b4", "Moments of Inertia of Regular Bodies"),
    "radius-of-gyration": ("1a7ed004-c76e-4229-81c1-09d565d310b5", "Radius of Gyration"),
}

# One model throughout: two 0.5 kg masses at the ends of a 1 m light rod.
# The midpoint axis is perpendicular to the rod; each mass is 0.5 m from it.
MASS = 0.5
TOTAL_MASS = 1
HALF_LENGTH = 0.5
OMEGA = 2
STORY_I = 2 * MASS * HALF_LENGTH**2  # 0.25 kg m^2
STORY_K = 0.5 * STORY_I * OMEGA**2  # 0.5 J

MOI_PRESETS = [
    {"label": "Story", "values": {"M": 1, "L": 1, "omega": 2}},
    {"label": "Twice the distance", "values": {"M": 1, "L": 2, "omega": 2}},
    {"label": "Twice the mass", "values": {"M": 2, "L": 1, "omega": 2}},
    {"label": "Twice the speed", "values": {"M": 1, "L": 1, "omega": 4}},
]

physical = [
    P("mi-predict", r"Spin a negligible-mass rod $1\ \mathrm m$ long, with a $0.5\ \mathrm{kg}$ mass at each end, about a fixed axis through its midpoint and perpendicular to the rod. Its ends move in circles. A rigid body keeps the distances between its parts fixed. The axis is the stationary line about which it turns. Angular speed is the angle turned per second, measured in radians per second. **Predict first:** move the same two masses twice as far from the axis. Does the body become twice as hard to turn, or four times?", c=["definition-physical-significance-and-rot"]),
    CONTRAST("mi-speed-contrast", "Same mass, farther out",
        {"tool": "panels", "fig_id": "rod-two", "params": {"columns": 1, "letters": False, "panels": [
            {"tool": "moment_of_inertia", "params": {"body": "dumbbell", "M": 1, "L": 1, "scale": True, "values": True}, "caption": "Rod A: masses 0.5 m from the axis"},
            {"tool": "moment_of_inertia", "params": {"body": "dumbbell", "M": 1, "L": 2, "scale": True, "values": True}, "caption": "Rod B: the same masses 1 m from the axis"}]}},
        [{"title": "Rod A", "tone": "blue", "facts": [["total mass", r"$M=1\ \mathrm{kg}$"], ["each mass from axis", r"$0.5\ \mathrm m$"], ["moment of inertia", r"$I=0.25\ \mathrm{kg\,m^2}$"], [r"energy at $2\ \mathrm{rad\,s^{-1}}$", r"$K=0.5\ \mathrm J$"]]},
         {"title": "Rod B", "tone": "green", "facts": [["total mass", r"$M=1\ \mathrm{kg}$"], ["each mass from axis", r"$1\ \mathrm m$"], ["moment of inertia", r"$I=1\ \mathrm{kg\,m^2}$"], [r"energy at $2\ \mathrm{rad\,s^{-1}}$", r"$K=2\ \mathrm J$"]]}],
        r"Same mass, same spin: twice as far out gives four times the moment of inertia. Where the mass sits matters, not only how much.",
        c=["definition-physical-significance-and-rot"]),
    D("mi-definition", "Moment of inertia", r"We define a new parameter characterising the rigid body, called the moment of inertia $I$, given by $I=\sum_{i=1}^{n}m_i r_i^2$.",
      latex=r"I=\sum_{i=1}^{n}m_i r_i^2", quick=r"$I=\sum_i m_i r_i^2$ about a specified axis.", c=["definition-physical-significance-and-rot"]),
    P("mi-axis-distance", r"Here $r_i$ is the shortest distance from particle $i$ to the specified axis, measured at a right angle. Particle $i$ is one small part of the body treated as a point mass. $n$ is the number of particles. Mass distribution means where the masses lie.", c=["definition-physical-significance-and-rot"]),
    FX("mi-i-formula", "Moment of inertia", r"I=\sum_{i=1}^{n}m_i r_i^2", r"$I=\sum_{i=1}^{n}m_i r_i^2$",
       where=[(r"I", "moment of inertia about the chosen axis"), (r"i", "label for one particle"), (r"n", "number of particles"), (r"m_i", "mass of particle i"), (r"r_i", "perpendicular distance of particle i from the axis")],
       note=r"SI unit $\mathrm{kg\,m^2}$; dimensions $[\mathrm{ML^2}]$. $I=0$ if all mass lies on the axis. Each particle's contribution grows with the square of its distance. At the same $\omega$, a particle farther from the axis moves faster and has more kinetic energy.", c=["definition-physical-significance-and-rot"]),
    DER("mi-energy-derivation", "Why the square of distance appears", r"A rigid body turns about a fixed axis. Rotational kinetic energy is the energy of its turning motion. Each particle has the same angular speed $\omega$, its own distance $r_i$ and speed $v_i$; $k_i$ is its kinetic energy and $K$ is the body's total kinetic energy.",
        [(r"v_i=r_i\omega", r"Particles off the axis travel in circles; a particle on the axis has $r_i=v_i=0$, so $v_i=r_i\omega$ holds for it too. In time $t$, an off-axis particle travels arc length $s=r_i\theta$; dividing by $t$ gives $v_i=r_i\omega$."),
         (r"k_i=\frac12m_iv_i^2=\frac12m_ir_i^2\omega^2", "Substitute the circular speed into the kinetic energy of one particle."),
         (r"K=\sum_{i=1}^{n}k_i=\frac12\sum_{i=1}^{n}(m_ir_i^2\omega^2)", "Add the kinetic energies of all n particles."),
         (r"K=\frac12\omega^2\sum_{i=1}^{n}m_ir_i^2=\frac12I\omega^2", r"The common $\omega$ comes outside the sum; the remaining sum is the definition of $I$.")],
        r"K=\frac12I\omega^2", r"For fixed-axis rotation, $K=\tfrac12I\omega^2$.", c=["definition-physical-significance-and-rot"]),
    FX("mi-k-formula", "Rotational kinetic energy", r"K=\frac12I\omega^2", r"$K=\tfrac12I\omega^2$",
       where=[(r"K", r"total rotational kinetic energy, in joules"), (r"I", r"moment of inertia about the fixed axis, in $\mathrm{kg\,m^2}$"), (r"\omega", r"common angular speed of all particles, in $\mathrm{rad\,s^{-1}}$")],
       note=r"Dimensions of $K$: $[\mathrm{ML^2T^{-2}}]$. For a fixed body and axis, $K=0$ when $\omega=0$.", c=["definition-physical-significance-and-rot"]),
    P("mi-speed-numbers", r"For the story, doubling $\omega$ from $2$ to $4\ \mathrm{rad\,s^{-1}}$ raises $K$ from $0.5$ to $2\ \mathrm J$ while $I$ stays $0.25\ \mathrm{kg\,m^2}$.", c=["definition-physical-significance-and-rot"]),
    P("mi-story-numbers", r"Each story mass is $0.5\ \mathrm{kg}$ and lies $0.5\ \mathrm m$ from the axis. At $\omega=2\ \mathrm{rad\,s^{-1}}$, each speed is $v=r\omega=0.5\times2=1\ \mathrm{m\,s^{-1}}$. Each mass has $k=\tfrac12(0.5)(1)^2=0.25\ \mathrm J$ of kinetic energy. Together they have $K=0.5\ \mathrm J$. Their moment of inertia is $I=0.5(0.5)^2+0.5(0.5)^2=0.25\ \mathrm{kg\,m^2}$. Then $K=\tfrac12(0.25)(2)^2=0.5\ \mathrm J$.", c=["definition-physical-significance-and-rot"]),
    CARDS("mi-trans-rot-cards", "The same mass: moving along and turning", [
        {"title": r"Moving along: $K=\tfrac12Mv^2$", "tone": "blue", "latex": [r"M=1\ \mathrm{kg},\quad v=1\ \mathrm{m\,s^{-1}}", r"K=\tfrac12Mv^2=\tfrac12(1)(1)^2"], "result": r"$0.5\ \mathrm J$"},
        {"title": r"Turning: $K=\tfrac12I\omega^2$", "tone": "red", "latex": [r"I=0.25\ \mathrm{kg\,m^2},\quad \omega=2\ \mathrm{rad\,s^{-1}}", r"K=\tfrac12I\omega^2=\tfrac12(0.25)(2)^2"], "result": r"$0.5\ \mathrm J$"}],
        caption=r"$I$ plays the part of mass, and $\omega$ the part of speed.", c=["definition-physical-significance-and-rot"]),
    P("mi-analogy", r"Translational motion means all points move together without turning. Here $M$ is total mass and $v$ is translation speed. Compare $K_{\rm trans}=\tfrac12Mv^2$ with $K_{\rm rot}=\tfrac12I\omega^2$: angular speed $\omega$ corresponds to linear speed $v$, and $I$ plays the role of mass $M$. Mass resists changes in linear motion. $I$ measures resistance to changes in rotation about the stated axis.", c=["definition-physical-significance-and-rot"]),
    L("mi-properties-list", [r"Mass, shape and size of the body.", r"How mass is distributed at different distances from the axis; mass farther out contributes more because its distance is squared.", r"Position and orientation (direction) of the axis relative to the body.", r"$I$ is a property of both the body and the chosen axis. Changing only $\omega$ does not change $I$; the body's total mass stays the same when the axis changes."], title="What fixes $I$?", c=["definition-physical-significance-and-rot", "definition-physical-significance-and-rot-axis-dependence"]),
    CORE(TRAP("mi-speed-trap", r"**Twice $\omega$ means twice $I$.** No: $I$ uses masses and their distances, while $K$ becomes four times as large when $\omega$ doubles at fixed $I$.", r"Changing speed alone changes $K$, not $I$.", c=["definition-physical-significance-and-rot"])),
    CORE(TRAP("mi-distance-trap", r"**Use the distance to any point on the axis.** Use the shortest, perpendicular distance from each particle to the specified axis.", r"Use perpendicular distance to the specified axis.", c=["definition-physical-significance-and-rot"])),
    CORE(TIP("mi-solving-tip", r"Choose the axis; mark each perpendicular distance; calculate and add $m_i r_i^2$; only then use $K=\tfrac12I\omega^2$. Check $I$ in $\mathrm{kg\,m^2}$ and $K$ in J.")),
    CHK("mi-check", [
        (r"The story rod's angular speed doubles while its mass and axis stay fixed. What happens to $I$ and $K$?", [r"$I$ doubles, $K$ doubles", r"$I$ stays $0.25\ \mathrm{kg\,m^2}$, $K$ becomes $2\ \mathrm J$", r"$I$ stays $0.25\ \mathrm{kg\,m^2}$, $K$ becomes $1\ \mathrm J$", r"$I$ quadruples, $K$ stays $0.5\ \mathrm J$"], 1, r"$I$ stays $0.25\ \mathrm{kg\,m^2}$ and $K$ becomes $2\ \mathrm J$. B treats $I$ as speed-dependent; C omits the square of speed; D assigns the speed square to $I$ instead of $K$."),
        (r"One $0.5\ \mathrm{kg}$ mass is on the axis and the other is $0.5\ \mathrm m$ away. What is their $I$ about that axis?", [r"$0.25\ \mathrm{kg\,m^2}$", r"$0$", r"$0.125\ \mathrm{kg\,m^2}$", r"$0.5\ \mathrm{kg\,m^2}$"], 2, r"$0.5(0)^2+0.5(0.5)^2=0.125\ \mathrm{kg\,m^2}$. A counts both masses at $0.5\ \mathrm m$; B ignores the off-axis mass; D drops the distance square and uses total mass."),
    ], explain=(r"Why does $I$ play the role of mass in fixed-axis rotation?", [r"$K_{\rm trans}=\tfrac12Mv^2$", r"$K_{\rm rot}=\tfrac12I\omega^2$", r"$\omega$ corresponds to $v$ and $I$ to $M$", r"$I$ measures resistance to change of rotational motion and depends on axis and distribution."]), c=["definition-physical-significance-and-rot", "definition-physical-significance-and-rot-k-formula", "definition-physical-significance-and-rot-axis-dependence"]),
]

regular = [
    P("rb-predict", r"The two $0.5\ \mathrm{kg}$ masses sit at the ends of the story rod. **Predict first:** with total mass unchanged, if the distance of both masses from the midpoint axis doubles, is $I$ twice or four times as large?", c=["moments-of-inertia-of-regular-bodies-definition"]),
    D("rb-definition", "Moment of inertia as mass distribution", r"The moment of inertia is a measure of the way in which different parts of the body are distributed at different distances from the axis.", quick=r"Mass farther from the axis has a larger $mr^2$ contribution.", c=["moments-of-inertia-of-regular-bodies-definition"]),
    P("rb-fig-explain", r"Our story model has {{phy11-06-fig-6-28.masses|two masses $M/2$ on a negligible-mass rod}} rotating about {{phy11-06-fig-6-28.axis|an axis through their centre of mass $C$, perpendicular to the rod}}; {{phy11-06-fig-6-28.dims|each mass is at distance $l/2$}}. The centre of mass is the balance point for these equal masses. In our story, $M=1\ \mathrm{kg}$ and $l=1\ \mathrm m$.", c=["moments-of-inertia-of-regular-bodies-definition"]),
    {"id": "blk-phy11-06-fig-6-28", "type": "figure", "level": "core", "fig_id": "phy11-06-fig-6-28", "tool": "moment_of_inertia", "params": {"body": "dumbbell", "M": 1, "L": 1},
     "caption": r"Fig. 6.28: two equal masses on a light rod. Tap each case and compare the $I$ readout; $k$ is an equivalent distance explained in the next subtopic. The sliders change $M$ and $L$; the presets also set angular speed.", "presets": MOI_PRESETS, "cards": True, "concepts": ["moments-of-inertia-of-regular-bodies-definition", "moments-of-inertia-of-regular-bodies-values"]},
    FX("rb-pair-formula", "Pair of end masses", r"I=2(M/2)(l/2)^2=Ml^2/4", r"$I=2(M/2)(l/2)^2=Ml^2/4$",
       where=[(r"M", "total mass of the pair"), (r"l", "rod length"), (r"M/2", "mass of each point mass"), (r"l/2", "perpendicular distance of each mass from the axis")],
       note=r"SI unit $\mathrm{kg\,m^2}$; dimensions $[\mathrm{ML^2}]$. The rod's mass is negligible, so add the two equal $mr^2$ contributions.", c=["moments-of-inertia-of-regular-bodies-definition"]),
    SEE(EX("rb-pair-example", r"Find the moment of inertia of two equal masses at the ends of a light rod of length $l$, total mass $M$, about the perpendicular axis through the centre of mass (Fig. 6.28). Then use the story values.", [
        r"**Which rule?** Sum $m_i r_i^2$ about the midpoint axis. Each mass is $M/2$ at distance $l/2$.",
        r"$I=(M/2)(l/2)^2+(M/2)(l/2)^2=Ml^2/8+Ml^2/8=Ml^2/4$.",
        r"For the story, $I=2(0.5)(0.5)^2=0.25\ \mathrm{kg\,m^2}$.",
        r"Check: both terms are positive and have units $\mathrm{kg\,m^2}$."]),
        {"type": "faded", "label": "Your turn: extend the rod", "data": {
            "title": "Two 0.5 kg masses, 2 m apart",
            "problem": r"The two $0.5\ \mathrm{kg}$ masses are at the ends of a light rod of length $2\ \mathrm m$. Find $I$ about the same middle axis.",
            "steps": [
                {"show": r"$r=l/2=1\ \mathrm m$", "say": "Each mass is half the rod length from the axis."},
                {"show": r"$I=\sum_i m_i r_i^2$", "say": "Use the perpendicular distance in each mass’s contribution, then add both contributions.", "ask": {"prompt": r"Which distance enters $mr^2$?", "choices": ["1 m", "2 m", "0.5 m"], "answer": 0, "why": ["", "2 m is the full rod length.", "0.5 m is the old half-length."]}},
                {"show": r"$I=2(0.5)(1)^2=1\ \mathrm{kg\,m^2}$", "say": "Add the two equal contributions.", "ask": {"prompt": r"Compared with $0.25\ \mathrm{kg\,m^2}$, this is:", "choices": ["four times", "twice", "unchanged"], "answer": 0, "why": ["", "Doubling distance at fixed mass multiplies each squared-distance term by four.", "The distance changed, so I changed."]}},
            ], "result": r"$1\ \mathrm{kg\,m^2}$"}}),
    P("rb-ring-picture", r"For a thin ring, every small mass element is a perpendicular distance $R$ from the {{phy11-06-table-6-1.row-1|axis through its centre and perpendicular to its plane}}, and each moves at $v=R\omega$. Since all mass is at the same distance, the sum of the squared-distance contributions is simple.", c=["moments-of-inertia-of-regular-bodies-values"]),
    EX("rb-ring-example", r"A thin ring of total mass $M$ and radius $R$ rotates in its own plane about the axis through its centre. Find its moment of inertia, then calculate $I$, $v$ and $K$ for $M=1\,\mathrm{kg}$, $R=0.5\,\mathrm m$ and $\omega=2\,\mathrm{rad\,s^{-1}}$.", [
        r"**Which rule?** Every mass element is at distance $R$, so $I=\sum_i m_iR^2=MR^2$.",
        r"Every element moves at $v=R\omega$, so $K=\tfrac12Mv^2=\tfrac12MR^2\omega^2$. Comparing with $K=\tfrac12I\omega^2$ gives $I=MR^2$.",
        r"With the story values, $v=R\omega=0.5\times2=1\ \mathrm{m\,s^{-1}}$, $I=1(0.5)^2=0.25\ \mathrm{kg\,m^2}$, and $K=\tfrac12(1)(1)^2=0.5\ \mathrm J$.",
        r"Check directly: $\sum_i m_iR^2=R^2\sum_i m_i=MR^2$, in $\mathrm{kg\,m^2}$. The ring is a new body with the same story values."], c=["moments-of-inertia-of-regular-bodies-values"]),
    P("rb-table-picture", r"Read each row by matching body and axis: for a thin ring, {{phy11-06-table-6-1.row-1|the central perpendicular axis}} gives $I=MR^2$, while {{phy11-06-table-6-1.row-2|a diameter}} gives $I=MR^2/2$. More ring mass lies far from the first axis, which explains its larger value; the same match applies to {{phy11-06-table-6-1.row-3|a thin rod at its midpoint}}, {{phy11-06-table-6-1.row-4|a disc's perpendicular axis}}, and {{phy11-06-table-6-1.row-5|a disc's diameter}}. Use the listed axes for {{phy11-06-table-6-1.row-6|a hollow cylinder}}, {{phy11-06-table-6-1.row-7|a solid cylinder}}, and {{phy11-06-table-6-1.row-8|a solid sphere}}.", c=["moments-of-inertia-of-regular-bodies-values"]),
    L("rb-table-reading-steps", ["Name the body.", "Match the axis in the question to the axis in its row.", "Use the moment of inertia listed for that body-axis pair."], title="How to use Table 6.1", c=["moments-of-inertia-of-regular-bodies-values"]),
    F("phy11-06-table-6-1", "moment_of_inertia", {"table": True}, "Table 6.1: press Play to see the specified rotation axes.", c=["moments-of-inertia-of-regular-bodies-values"]),
    CORE(TRAP("rb-endmass-trap", r"**A light rod with two end masses has $I=ML^2/12$.** That formula is for a uniformly distributed thin rod. For the negligible-mass rod with two point masses, $I=Ml^2/4$. A disc also has different values for its {{phy11-06-table-6-1.row-4|central perpendicular}} and {{phy11-06-table-6-1.row-5|diameter}} axes: $MR^2/2$ and $MR^2/4$.", r"End masses: $Ml^2/4$; uniform rod: $ML^2/12$. Specify the axis.", c=["moments-of-inertia-of-regular-bodies-values"])),
    CORE(TIP("rb-tip", r"Name the body, mark the axis, then select the formula. For a pair, sum each $mr^2$. Check the answer has units $\mathrm{kg\,m^2}$ and grows fourfold when every distance doubles at fixed mass.")),
    CHK("rb-check", [
        (r"The story's equal masses move from $0.5\ \mathrm m$ to $1\ \mathrm m$ from the middle axis; mass is unchanged. $I$ becomes:", [r"$0.5\ \mathrm{kg\,m^2}$", r"$0.25\ \mathrm{kg\,m^2}$", r"$2\ \mathrm{kg\,m^2}$", r"$1\ \mathrm{kg\,m^2}$"], 3, r"Each distance doubles, so each $mr^2$ term becomes four times as large: $I=2(0.5)(1)^2=1$. A uses a linear distance factor; B ignores the redistribution; C also doubles the mass."),
        (r"A disc of mass $1\ \mathrm{kg}$ and radius $0.5\ \mathrm m$ turns about a diameter. Its $I$ is:", [r"$0.25\ \mathrm{kg\,m^2}$", r"$0.0625\ \mathrm{kg\,m^2}$", r"$0.125\ \mathrm{kg\,m^2}$", r"$0.0833\ \mathrm{kg\,m^2}$"], 1, r"$MR^2/4=1(0.5)^2/4=0.0625\ \mathrm{kg\,m^2}$. A uses the ring's central perpendicular axis; B uses the disc's central perpendicular axis; D uses the rod expression with $L=1\ \mathrm m$."),
    ], explain=(r"Why do a ring and a disc of the same mass and radius have different $I$ about their central perpendicular axes?", ["The axis is specified.", r"Ring mass is all at distance $R$; a disc has mass at a range of smaller distances.", r"The sum $mr^2$ weights distant mass more.", r"Their values are $MR^2$ and $MR^2/2$."]), c=["moments-of-inertia-of-regular-bodies-values"]),
]

gyration = [
    P("rg-predict", r"The story has two $0.5\ \mathrm{kg}$ masses, both $0.5\ \mathrm m$ from the axis. For calculating $I$, replace them with one point mass of $1\ \mathrm{kg}$. **Predict first:** how far from the same axis must that point mass be to give the same $I$?", c=["radius-of-gyration-definition"]),
    D("rg-definition", "Radius of gyration", r"The radius of gyration of a body about an axis is the distance from the axis of a mass point. This point's mass equals the mass of the whole body. Its moment of inertia equals the body's moment of inertia about that axis.", latex=r"I=Mk^2", quick=r"$k$ is the equivalent whole-mass distance for the same axis and $I$.", c=["radius-of-gyration-definition"]),
    FX("rg-formula", "Radius of gyration", r"I=Mk^2,\qquad k=\sqrt{I/M}\quad(M>0)", r"$I=Mk^2$, so $k=\sqrt{I/M}$ for $M>0$.",
       where=[(r"I", "moment of inertia about the chosen axis"), (r"M", "total mass of the body"), (r"k", "equivalent distance from that axis")],
       note=r"$k$ is a geometric property of the body and axis. Unit m; dimension $[L]$. $I$ has unit $\mathrm{kg\,m^2}$ and dimension $[\mathrm{ML^2}]$. $k=0$ if all mass lies on the axis. A point mass $M$ at distance $k$ has $I=Mk^2$.", c=["radius-of-gyration-definition"]),
    P("rg-story-values", r"For the story pair, $k=\sqrt{0.25/1}=0.5\ \mathrm m$, and $1(0.5)^2=0.25\ \mathrm{kg\,m^2}$. If the rod length doubles while the two masses stay the same, $I=1\ \mathrm{kg\,m^2}$ and $k=\sqrt{1/1}=1\ \mathrm m$.", c=["radius-of-gyration-definition"]),
    L("rg-cases", [
        r"Uniform thin rod, length $L$, about the perpendicular midpoint axis: $I=ML^2/12=Mk^2$, so $k^2=L^2/12$ and $k=L/\sqrt{12}$. At $L=1\ \mathrm m$, $k=1/\sqrt{12}\approx0.2887\ \mathrm m$.",
        r"Circular disc, radius $R$, about a diameter: $I=MR^2/4=Mk^2$, so $k=R/2$. At $R=0.5\ \mathrm m$, $k=0.25\ \mathrm m$.",
    ], title="Two standard cases", c=["radius-of-gyration-definition"]),
    P("rg-flywheel", r"A **flywheel** is a disc with a large moment of inertia used in machines that produce rotation, such as steam and automobile engines. It resists a sudden increase or decrease in rotational speed. The speed can still change, but more gradually; this reduces jerks and makes the vehicle ride smoother. The longer story rod has $I=1\ \mathrm{kg\,m^2}$, so about its midpoint axis it resists a change in rotational motion more than the original, with $I=0.25\ \mathrm{kg\,m^2}$.", c=["radius-of-gyration-flywheel"]),
    CORE(TRAP("rg-distance-trap", r"**$k$ is the body's physical radius or the farthest particle distance.** It is an equivalent distance and may differ from either. For a disc about a diameter, $k=R/2$, not $R$.", r"$k$ is an equivalent distance, not necessarily the body's radius.", c=["radius-of-gyration-definition"])),
    CORE(TRAP("rg-flywheel-trap", r"**A flywheel makes speed impossible to change.** It resists sudden changes; the speed can change gradually.", r"A flywheel resists sudden change; it does not prevent all change.", c=["radius-of-gyration-flywheel"])),
    CORE(TIP("rg-tip", r"Use the correct axis to find $I$; divide by total $M$; take the square root; check the answer is a length. For $I=Mk^2$, square $k$ before multiplying.")),
    CHK("rg-check", [
        (r"For the story pair, $M=1\ \mathrm{kg}$ and $I=0.25\ \mathrm{kg\,m^2}$. What is $k$?", [r"$0.25\ \mathrm m$", r"$1\ \mathrm m$", r"$0.5\ \mathrm m$", r"$0.0625\ \mathrm m$"], 2, r"$k=\sqrt{I/M}=\sqrt{0.25}=0.5\ \mathrm m$. A omits the square root; C uses the full rod length; D squares 0.25 instead of taking its root."),
        ("Two otherwise comparable flywheels are acted on by the same turning influence. Which has more resistance to a sudden change in rotational speed?", ["the one with smaller I", "both equally, regardless of I", "neither can change speed", "the one with larger I"], 3, "A reverses rotational inertia's role; B ignores how resistance depends on I; C mistakes resistance for impossibility."),
    ], explain=(r"What does radius of gyration mean, and how would you find it?", ["Specify the axis.", "Use a point mass equal to the total body mass.", r"Give it the same $I$ as the body: $I=Mk^2$.", r"$k=\sqrt{I/M}$, and $k$ is a length."]), c=["radius-of-gyration-definition"]),
]

CONCEPTS = {
    "definition-physical-significance-and-rot": con("mi-definition", "Moment of inertia", r"$I=\sum_i m_i r_i^2$ about a specified axis; it stays fixed when only speed changes."),
    "definition-physical-significance-and-rot-k-formula": con("mi-k-formula", "Rotational kinetic energy", r"For fixed-axis rotation, $K=\tfrac12I\omega^2$; doubling $\omega$ quadruples $K$."),
    "definition-physical-significance-and-rot-axis-dependence": con("mi-properties-list", "Moment of inertia depends on the axis", r"$I$ depends on the body's mass distribution and the chosen axis, but not on speed alone."),
    "moments-of-inertia-of-regular-bodies-definition": con("rb-pair-formula", "Moment of inertia of a pair", r"Sum each mass times its squared perpendicular distance from the axis."),
    "moments-of-inertia-of-regular-bodies-values": con("rb-table-picture", "Standard moments of inertia", "Choose the formula for both the body and its stated axis."),
    "radius-of-gyration-definition": con("rg-definition", "Radius of gyration", r"It is the equivalent whole-mass distance for the body's I about the chosen axis."),
    "radius-of-gyration-flywheel": con("rg-flywheel", "Flywheel", "Large I resists sudden changes in rotational speed and allows gradual change."),
}

RECAP = [
    r"For fixed-axis rotation, each particle has $v_i=r_i\omega$; all particles share $\omega$.",
    r"$I=\sum_i m_i r_i^2$ uses each particle's perpendicular distance to the specified axis; unit $\mathrm{kg\,m^2}$, dimensions $[\mathrm{ML^2}]$.",
    r"$K=\tfrac12I\omega^2$; doubling $\omega$ at fixed $I$ makes $K$ four times as large, while $I$ is unchanged.",
    r"A ring about its central perpendicular axis has $I=MR^2$; two end masses on a light rod about its midpoint have $I=Ml^2/4$.",
    r"Standard body formulas depend on the axis; Table 6.1 gives eight body-axis pairs.",
    r"Radius of gyration: $I=Mk^2$, $k=\sqrt{I/M}$; k is an equivalent length for the chosen axis.",
    r"A flywheel has large I, resists sudden speed changes, and lets rotational speed change gradually.",
]

order = ["definition-physical-significance-and-rot", "moments-of-inertia-of-regular-bodies", "radius-of-gyration"]
NOTE = note("6.9", TOPIC["id"], TOPIC["name"], [sub(k, SUB[k][0], SUB[k][1], {order[0]: physical, order[1]: regular, order[2]: gyration}[k]) for k in order], CONCEPTS, RECAP)
NOTE["author"] = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
