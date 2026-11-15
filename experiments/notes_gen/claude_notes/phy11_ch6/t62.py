"""6.2 Centre of mass, written to the teacher's plan and spec v3."""
from build import *

TOPIC_ID = "ea360f7f-b43d-4f13-9b5d-bcff843ab69f"
S1 = ("centre-of-mass-of-two-particle-and-n-par", "dbc792fd-b3ec-4a20-a281-e4ac4806b946",
      "Centre of Mass of Two-Particle and N-Particle Systems")
S2 = ("centre-of-mass-of-continuous-mass-distri", "d5f0b30b-c317-440e-b43b-fd6d093209d4",
      "Centre of Mass of Continuous Mass Distributions")

STORY = {"masses": [{"at": 1, "m": 3, "label": "m_1 = 3 kg"},
                     {"at": 5, "m": 1, "label": "m_2 = 1 kg"}],
         "line": True, "balance": True, "build": True}

# 1. Two-particle and n-particle systems
particles = [
    P("cm-p1", r"A light rod carries a **3 kg** mass at $x=1\ \mathrm m$ and a **1 kg** mass at $x=5\ \mathrm m$. "
      r"**Predict first:** should a support go at the midpoint $x=3\ \mathrm m$, nearer the 3 kg mass, or nearer the 1 kg mass?", c=["cm-particle-mean"]),
    F("phy11-06-extra-cm-balance", "centre_of_mass",
      {"masses": [{"at": 1, "m": 3, "label": "m_1 = 3 kg"}, {"at": 5, "m": 1, "label": "m_2 = 1 kg"}],
       "line": True, "balance": True, "build": True},
      r"Two masses at $x=1$ m and $x=5$ m; C is at $X=2$ m.", c=["cm-particle-mean"]),
    P("cm-p2", r"The support goes at $X=2\ \mathrm m$, nearer the heavier mass. Treat each mass as a particle, an object represented by a point; "
      r"together they form the system. A mass-weighted mean is an average in which a larger mass has more influence. In a uniform gravitational "
      r"field, the weights are $3g$ and $g$; their turning effects about the support are $3g\times1$ and $g\times3$, so they balance. "
      r"The {{phy11-06-extra-cm-balance.axes|axis}} measures positions from the {{phy11-06-extra-cm-balance.axes|origin}}; "
      r"the {{phy11-06-extra-cm-balance.masses|masses}} sit at the marked {{phy11-06-extra-cm-balance.dims|positions}}, and the "
      r"{{phy11-06-extra-cm-balance.cm|centre of mass}} lies above the {{phy11-06-extra-cm-balance.support|support}}.", c=["cm-particle-mean"]),
    D("cm-def", "Centre of mass", r"The centre of mass of the system is that point C which is at a distance $X$ from O, where $X$ is given by $X=\dfrac{m_1x_1+m_2x_2}{m_1+m_2}$.",
      latex=r"X=\frac{m_1x_1+m_2x_2}{m_1+m_2}", quick="Centre of mass is the mass-weighted mean position.", c=["cm-particle-mean"]),
    P("cm-p3", r"A **coordinate** is a signed position measured from a chosen origin. Use the same origin for $x_1$, $x_2$ and $X$. "
      r"Each position is multiplied by its own mass before the products are added, so a heavier particle pulls the mean closer to itself.", c=["cm-particle-mean"]),
    FX("cm-f1", "Two-particle centre of mass", r"X=\frac{m_1x_1+m_2x_2}{m_1+m_2}",
       r"$X=\dfrac{m_1x_1+m_2x_2}{m_1+m_2}$; each coordinate is measured from the same origin.",
       where=[(r"m_1,m_2", "the two particle masses, in kg"), (r"x_1,x_2", "their signed coordinates from O, in m"),
              (r"X", "the signed coordinate of C from O, in m")],
       note=r"Coordinate unit: m; dimension: $[L]$. Mass unit: kg. The denominator is the total mass.", c=["cm-particle-mean"]),
    P("cm-p4", r"In the rod story, $M=3+1=4\ \mathrm{kg}$ and $X=[3(1)+1(5)]/4=2\ \mathrm m$.", c=["cm-particle-mean"]),
    P("cm-p5", r"Keep both positions fixed. Predict first: where will C move if both masses are 1 kg?", c=["cm-particle-mean"]),
    CONTRAST("cm-contrast", "Same positions, equal masses",
      None,
      [{"title": "Story masses", "tone": "blue", "facts": [["masses", r"$3\ \mathrm{kg}$ at $1\ \mathrm m$; $1\ \mathrm{kg}$ at $5\ \mathrm m$"], ["centre", r"$X=[3(1)+1(5)]/4=2\ \mathrm m$"]]},
       {"title": "Equal masses", "tone": "green", "facts": [["masses", r"$m_1=m_2=m$ at $1$ m and $5$ m"], ["centre", r"$X=(m(1)+m(5))/(2m)=(1+5)/2=3\ \mathrm m$"]]}],
      r"Mass weighting shifts C toward the heavier mass; equal masses put C halfway between the positions.", c=["cm-particle-mean"]),
    P("cm-p6", r"Fig. 6.7 is a separate example with 2 kg at $x_1=2$ and 3 kg at $x_2=5$. Its "
      r"{{phy11-06-fig-6-7.axes|axis}} starts at O; the {{phy11-06-fig-6-7.masses|particles}} have these masses, their "
      r"{{phy11-06-fig-6-7.dims|coordinates}} are measured from O, and {{phy11-06-fig-6-7.cm|C}} is their weighted mean: "
      r"$X=[2(2)+3(5)]/5=19/5=3.8$ in the position units.", c=["cm-particle-mean"]),
    F("phy11-06-fig-6-7", "centre_of_mass",
      {"masses": [{"at": 2, "m": 2, "label": "m_1"}, {"at": 5, "m": 3, "label": "m_2"}], "line": True, "build": True},
      r"Fig. 6.7: two particles at $x_1=2$ and $x_2=5$; $X=(2\cdot2+3\cdot5)/5=3.8$.", c=["cm-particle-mean"]),
    P("cm-p7", r"For $n$ particles on a line, the **system** means the particles considered together. Add each mass times its signed "
      r"coordinate, then divide by the total mass. The symbol $\sum$ (capital sigma) means add the terms for every index from 1 to $n$.", c=["cm-n-particles"]),
    FX("cm-f2", "N-particle centre of mass on a line", r"M=\sum_{i=1}^{n}m_i,\qquad X=\frac{\sum_{i=1}^{n}m_ix_i}{M}",
       r"$M=\sum m_i$ and $X=\sum m_ix_i/M$.",
       where=[(r"n", "number of particles"), (r"i", "index naming a particle, from 1 to n"),
              (r"m_i", "mass of particle i, in kg"), (r"x_i", "signed coordinate of particle i from O, in m"),
              (r"M", r"total mass $\sum m_i$, in kg"), (r"X", "CM coordinate from the same O, in m"),
              (r"\sum", "add the indicated quantity over all particles")],
       note=r"The numerator has unit kg m; dividing by kg leaves m and dimension $[L]$.", c=["cm-n-particles"]),
    L("cm-list1", ["Choose the origin O and the positive direction of the axis.",
                   r"Write each signed coordinate $x_i$ with its own mass $m_i$.",
                   r"Add the mass-position products $m_ix_i$ and divide by $M=\sum m_i$."], style="number",
      title="Find the centre on a line", c=["cm-n-particles"]),
    P("cm-p8", r"The rod story is the $n=2$ case: $X=[3(1)+1(5)]/(3+1)=2\ \mathrm m$. In a plane, find the horizontal and vertical "
      r"coordinates separately. For three equal masses, the coordinate means put C at the triangle's **centroid**, the point where its "
      r"three **medians** meet. A median joins a vertex to the midpoint of the opposite side.", c=["cm-coordinates"]),
    FX("cm-f3", "Centre of mass in a plane and in space", r"X=\frac{\sum m_ix_i}{M},\quad Y=\frac{\sum m_iy_i}{M},\quad Z=\frac{\sum m_iz_i}{M}",
       r"Use a separate weighted mean for each coordinate.",
       where=[(r"(x_i,y_i,z_i)", "coordinates of particle i from the chosen origin"),
              (r"(X,Y,Z)", "coordinates of the centre of mass from that origin"),
              (r"M=\sum m_i", "total mass of the system")],
       note=r"For three particles in a plane, use $X=\sum_{i=1}^3m_ix_i/M$ and $Y=\sum_{i=1}^3m_iy_i/M$. Coordinates have unit m and dimension $[L]$.", c=["cm-coordinates"]),
    P("cm-p9", r"For equal masses $m$ at three triangle vertices, $m$ cancels: $X=(x_1+x_2+x_3)/3$ and $Y=(y_1+y_2+y_3)/3$. "
      r"That point is the centroid. In three dimensions the same rule adds the weighted $z$-coordinates too.", c=["cm-coordinates"]),
    FX("cm-f4", "Vector centre of mass", r"\mathbf r_i=x_i\hat{\mathbf i}+y_i\hat{\mathbf j}+z_i\hat{\mathbf k},\qquad \mathbf R=X\hat{\mathbf i}+Y\hat{\mathbf j}+Z\hat{\mathbf k}=\sum m_i\mathbf r_i/M",
       r"$\mathbf r_i=x_i\hat{\mathbf i}+y_i\hat{\mathbf j}+z_i\hat{\mathbf k}$ and $\mathbf R=X\hat{\mathbf i}+Y\hat{\mathbf j}+Z\hat{\mathbf k}=\sum m_i\mathbf r_i/M$.",
       where=[(r"\hat{\mathbf i},\hat{\mathbf j},\hat{\mathbf k}", "unit vectors pointing along the positive x-, y- and z-axes"),
              (r"\mathbf r_i", "position vector of particle i from O"), (r"\mathbf R", "position vector of C from O"),
              (r"M", "total mass of the system")],
       note=r"A vector has size and direction. Add the x, y and z components separately. $\mathbf r_i$ and $\mathbf R$ have unit m and dimension $[L]$.", c=["cm-vector"]),
    CARDS("cm-cards", "The same story, coordinates or vectors", [
      {"title": "Coordinates", "tone": "blue", "latex": [r"X=[3(1)+1(5)]/4=2", r"Y=[3(0)+1(0)]/4=0", r"Z=[3(0)+1(0)]/4=0"], "result": r"$(X,Y,Z)=(2,0,0)\ \mathrm m$"},
      {"title": "Vectors", "tone": "green", "latex": [r"\mathbf r_1=1\hat{\mathbf i}\ \mathrm m,\quad \mathbf r_2=5\hat{\mathbf i}\ \mathrm m", r"\mathbf R=[3(1\hat{\mathbf i})+1(5\hat{\mathbf i})]/4"], "result": r"$\mathbf R=2\hat{\mathbf i}\ \mathrm m$"}],
      caption=r"Both methods give the same CM for the 3 kg and 1 kg story masses.", c=["cm-vector"]),
    P("cm-p10", r"If O is moved to C, then $\mathbf R=0$ and $\sum m_i\mathbf r_i=0$. In the rod story, the new coordinates are $-1$ m "
      r"and $+3$ m, so $3(-1)+1(3)=0\ \mathrm{kg\,m}$. The particles did not move; only the origin and their coordinates changed.", c=["cm-vector"]),
    CORE(TRAP("cm-tr2", r"**Do not average positions without their masses.** In the story, $(1+5)/2=3$ m is wrong because the masses are 3 kg and 1 kg; the weighted result is 2 m.",
              r"Weight every coordinate by its matching particle mass.", c=["cm-particle-mean"])),
    TRAP("cm-tr3", r"**$\sum m_i\mathbf r_i=0$ only when the origin is at C.** From the original origin the story gives $[3(1)+1(5)]\hat{\mathbf i}=8\hat{\mathbf i}\ \mathrm{kg\,m}$.",
         r"The weighted vector sum is zero only in CM coordinates.", c=["cm-vector"]),
    TIP("cm-tip", r"Choose one origin and axis directions. Make a mass-coordinate table. Find each coordinate using the same total mass. Check units, symmetry, and whether C is nearer the heavier mass."),
    P("cm-ex1-p", r"**Example 6.1.** Three particles of 100 g, 150 g and 200 g occupy O, A and B, the vertices of an equilateral triangle of side 0.5 m. Find C.", c=["cm-coordinates"]),
    P("cm-ex1-fig-p", r"Choose O $(0,0)$, A $(0.5,0)$ and B $(0.25,0.25\sqrt3)$ m. The "
      r"{{phy11-06-fig-6-9.axes|axes}} set the coordinates; the {{phy11-06-fig-6-9.edges|edges}} are the 0.5 m sides; "
      r"the {{phy11-06-fig-6-9.masses|100 g, 150 g and 200 g particles}} are at O, A and B; "
      r"{{phy11-06-fig-6-9.cm|C}} is their mass-weighted position.", c=["cm-coordinates"]),
    F("phy11-06-fig-6-9", "centre_of_mass",
      {"masses": [{"at": [0, 0], "m": 100, "label": "100 g", "name": "O"},
                  {"at": [0.5, 0], "m": 150, "label": "150 g", "name": "A", "coord": "(0.5, 0)"},
                  {"at": [0.25, 0.433], "m": 200, "label": "200 g", "name": "B", "coord": "(0.25, 0.25√3)"}],
       "edges": [[0, 1], [1, 2], [2, 0]], "cm_coord": "(5/18, 1/(3√3))", "build": True},
      r"Fig. 6.9: the 100 g, 150 g and 200 g particles at O, A and B. Calculate with exact $0.25\sqrt3$ m coordinates.", c=["cm-coordinates"]),
    SEE(EX("cm-ex1", r"Find the centre of mass of the three particles in Example 6.1.", [
      r"**Which rule?** Use the mass-weighted coordinate formula separately for $X$ and $Y$.",
      r"Total mass: $M=100+150+200=450\ \mathrm g$. Coordinates: O $(0,0)$, A $(0.5,0)$ and B $(0.25,0.25\sqrt3)$ m.",
      r"$X=[100(0)+150(0.5)+200(0.25)]/450=(75+50)/450=125/450=5/18\ \mathrm m\approx0.2778\ \mathrm m$.",
      r"$Y=[100(0)+150(0)+200(0.25\sqrt3)]/450=50\sqrt3/450=\sqrt3/9=1/(3\sqrt3)\ \mathrm m\approx0.1925\ \mathrm m$.",
      r"Check: units are g m/g = m. The geometric centroid is $(0.25,\sqrt3/12)\approx(0.25,0.1443)$ m, which differs from the calculated C for these masses."], c=["cm-coordinates"]),
      {"type": "spot_mistake", "label": "Spot the mistake: unweighted y", "data": {
        "title": "One line is wrong", "problem": r"Find C for 100 g at O, 150 g at A and 200 g at B in the 0.5 m equilateral triangle.",
        "lines": [r"$M=450\ \mathrm g$", r"$X=[100(0)+150(0.5)+200(0.25)]/450=5/18\ \mathrm m$",
                  r"$Y=[0+0+0.25\sqrt3]/3=\sqrt3/12\ \mathrm m$", r"$(X,Y)=(5/18,\sqrt3/12)\ \mathrm m$"],
        "wrong": 2, "why": r"The y-coordinate mean was divided by three without weighting by the unequal masses.",
        "fix": r"$Y=[100(0)+150(0)+200(0.25\sqrt3)]/450=\sqrt3/9\ \mathrm m$."}}),
    CHK("cm-check", [
      (r"In the 3 kg and 1 kg rod story, where is C?", [r"$3\ \mathrm m$", r"$2\ \mathrm m$", r"$4\ \mathrm m$", r"$1\ \mathrm m$"], 1,
       r"$X=[3(1)+1(5)]/4=2$ m. The midpoint option ignores unequal masses; 4 m swaps the masses' positions; 1 m ignores the second particle."),
      (r"With the story's CM as origin, $\sum m_ix_i$ is:", [r"$8\ \mathrm{kg\,m}$", r"$4\ \mathrm{kg\,m}$", "zero", r"$-8\ \mathrm{kg\,m}$"], 2,
       r"The new coordinates are $-1$ m and $+3$ m, so $3(-1)+1(3)=0$. $8$ is the sum from the old origin; $4$ is total mass; $-8$ reverses the old sum."),
    ], explain=(r"Why is C nearer the heavier mass, and what changes when the origin is moved to C?",
      [r"Multiply each coordinate by its mass and divide by total mass.", r"In the story C is 2 m, nearer the 3 kg mass.",
       r"From C the coordinates are $-1$ m and $+3$ m, so the weighted sum is zero."]), c=["cm-particle-mean", "cm-vector"]),
]

# 2. Continuous mass distributions
continuous = [
    P("ct-p1", r"Spread the same 4 kg uniformly along the light rod from $x=1$ to $x=5$ m. **Predict first:** where is C now? Does it stay at 2 m?",
      c=["cm-continuous-mean"]),
    P("ct-p2", r"C is at $x=3$ m, the midpoint. Equal lengths on either side carry equal mass, so their weighted positions balance. This is a new mass distribution: the earlier story placed the same total mass in two particles at the ends.", c=["cm-continuous-mean"]),
    D("ct-def", "Homogeneous body", r"By a homogeneous body we mean a body with uniformly distributed mass.",
      quick="A homogeneous body has uniformly distributed mass.", c=["cm-symmetry"]),
    P("ct-p3", r"A rigid body is a body whose parts keep fixed distances from one another. A metre stick or flywheel contains closely packed particles; "
      r"treat its mass as continuously spread at the scale used, and divide it into small pieces of mass $\Delta m_i$ near $(x_i,y_i,z_i)$. "
      r"There are too many atoms or molecules to add one by one, so use the same particle formulas with these pieces.", c=["cm-continuous-mean"]),
    FX("ct-f1", "Centre of mass of small elements", r"X\approx\frac{\sum(\Delta m_i)x_i}{\sum\Delta m_i},\quad Y\approx\frac{\sum(\Delta m_i)y_i}{\sum\Delta m_i},\quad Z\approx\frac{\sum(\Delta m_i)z_i}{\sum\Delta m_i}",
       r"Treat each small piece as a particle, then make the pieces smaller.",
       where=[(r"\Delta m_i", "mass of small element i, in kg"), (r"(x_i,y_i,z_i)", "position of that element from the chosen origin, in m"),
              (r"\sum", "sum over all small elements"), (r"X,Y,Z", "coordinates of the centre of mass, in m")],
       note=r"These sums are approximate until the elements become arbitrarily small; CM coordinates have dimension $[L]$.", c=["cm-continuous-mean"]),
    P("ct-der-p", r"An integral adds the contributions of tiny pieces in the limit as the pieces become smaller.", c=["cm-continuous-mean"]),
    DER("ct-der", "From small pieces to an integral", r"$X\approx\frac{\sum x_i\Delta m_i}{\sum\Delta m_i}$", [
      (r"X=\lim_{n\to\infty}\frac{\sum x_i\Delta m_i}{\sum\Delta m_i}", "Take more pieces, each with less mass, so the approximation becomes exact."),
      (r"\sum\Delta m_i\to\int dm=M", "Adding every element's mass gives the body's total mass."),
      (r"\sum x_i\Delta m_i\to\int x\,dm", "Adding mass times position becomes an integral in the limit."),
      (r"X=\frac{1}{M}\int x\,dm", "Divide the mass-weighted position sum by total mass.")],
      r"X=\frac{1}{M}\int x\,dm", r"Replace the particle sum with an integral over all the mass.", c=["cm-continuous-mean"]),
    FX("ct-f2", "Centre of mass of a continuous body", r"X=\frac{1}{M}\int x\,dm,\quad Y=\frac{1}{M}\int y\,dm,\quad Z=\frac{1}{M}\int z\,dm,\quad \mathbf R=\frac{1}{M}\int\mathbf r\,dm",
       r"Integrate each mass-weighted coordinate, then divide by total mass.",
       where=[(r"dm", "tiny mass element, in kg"), (r"M=\int dm", "total mass, in kg"),
              (r"(x,y,z)", "coordinates of the element from the origin, in m"), (r"\mathbf r", "position vector of the element"),
              (r"(X,Y,Z),\mathbf R", "CM coordinates and position vector"), (r"\int", "sum contributions continuously over all elements")],
       note=r"The numerator has unit kg m and the denominator kg, so CM coordinates have unit m and dimension $[L]$. This is the particle weighted mean with tiny pieces.", c=["cm-continuous-mean"]),
    P("ct-p4", r"For the uniform 4 kg rod from $x=1$ to $x=5$ m, mass per length is $\lambda=4/4=1\ \mathrm{kg\,m^{-1}}$. A tiny length $dx$ "
      r"has mass $dm=\lambda\,dx$. Then $X=\frac14\int_1^5 x(1)\,dx=\frac14[x^2/2]_1^5=3\ \mathrm m$, the midpoint as expected. "
      r"If C is the origin, the rod runs from $x=-2$ m to $x=+2$ m, and $\int_{-2}^{2}x(1)\,dx=0\ \mathrm{kg\,m}$.", c=["cm-continuous-mean"]),
    P("ct-p5", r"For a continuous body whose origin is at C, $\mathbf R=0$, so $\int\mathbf r\,dm=0$ and each coordinate integral is zero: $\int x\,dm=\int y\,dm=\int z\,dm=0$. In the original coordinates for the uniform rod, $\int x\,dm=MX=4(3)=12\ \mathrm{kg\,m}$.", c=["cm-continuous-mean"]),
    P("ct-p6", r"Put the origin at the geometric centre of a thin uniform rod, with the x-axis along its length. Before Play, predict: what cancels the contribution of an element at $+x$?", c=["cm-symmetry"]),
    P("ct-p7", r"The {{phy11-06-fig-6-8.axes|axis}} runs along the rod through its centre; the {{phy11-06-fig-6-8.rod|thin rod}} has width and breadth (rectangular cross-section), or radius (cylindrical cross-section), much smaller than its length. Equal {{phy11-06-fig-6-8.elements|elements}} at $x$ and $-x$ give $x\,dm+(-x)\,dm=0$. Every pair cancels, so $\int x\,dm=0$ and C is at the rod's geometric centre.", c=["cm-symmetry"]),
    F("phy11-06-fig-6-8", "centre_of_mass", {"mode": "rod"},
      r"Fig. 6.8: origin at the centre of a thin uniform rod; equal elements at $+x$ and $-x$ cancel.", c=["cm-symmetry"]),
    L("ct-list1", [r"Reflection symmetry here means that each mass element has an equal partner at the opposite position. The geometric centre is the centre determined by the shape.",
                    r"A uniform thin rod has its CM at its geometric centre.",
                    r"The same reflection symmetry places the CM of a uniform ring, disc or sphere at its geometric centre.",
                    r"It also applies to thick rods with circular or rectangular cross-sections.",
                    r"For these shapes, equal elements at $(x,y,z)$ and $(-x,-y,-z)$ make each coordinate integral zero."],
      title="Symmetry locates the centre", c=["cm-symmetry"]),
    CORE(TRAP("ct-tr1", r"The centre of mass need not lie in the material: a uniform ring has its centre of mass at its empty centre.",
              r"A uniform ring has its centre of mass at its empty centre.", c=["cm-symmetry"])),
    CORE(TRAP("ct-tr2", r"**A rod's CM is not always at its midpoint.** The midpoint follows from a uniform mass distribution and reflection symmetry; the two end masses in the opening story gave $X=2$ m instead.",
              r"A uniform symmetric rod has its CM at its midpoint; other mass distributions may also place it there.", c=["cm-symmetry"])),
    TRAP("ct-tr3", r"**$\int x\,dm$ is not always zero.** It is zero when the origin is at C. For the uniform story rod with the original origin, it is $12\ \mathrm{kg\,m}$.",
         r"The coordinate integral vanishes when its origin is at C.", c=["cm-continuous-mean"]),
    TIP("ct-tip", r"Look for a uniform shape and symmetry first. Otherwise split the body into simple uniform pieces, place each piece's mass at its own CM, and use the weighted-coordinate formula. For an integral, choose an origin and express $dm$ using the integration variable."),
    P("ct-ex2-p", r"**Example 6.2.** Find the centre of mass of a uniform triangular lamina $LMN$. A lamina is a thin flat plate; uniform here means equal mass per equal area.", c=["cm-triangle"]),
    P("ct-ex2-fig-p", r"Divide the {{phy11-06-fig-6-10.lamina|lamina}} into narrow {{phy11-06-fig-6-10.strips|strips}} parallel to $MN$. "
      r"A median joins a vertex to the midpoint of the opposite side. The solution uses medians $LP$, $MQ$ and $NR$; the supplied scene omits the {{phy11-06-fig-6-10.medians|median lines}} and the {{phy11-06-fig-6-10.points|labels P, Q, R and G}}. Their geometry is explained in the steps below.", c=["cm-triangle"]),
    F("phy11-06-fig-6-10", "centre_of_mass", {"mode": "triangle", "hints": False},
      r"Fig. 6.10: strips parallel to $MN$ place C on median $LP$. The other medians and centroid are described in the solution.", c=["cm-triangle"]),
    EX("ct-ex2", r"Find the centre of mass of a uniform triangular lamina $LMN$.", [
      r"**Which rule?** Use symmetry of narrow uniform strips and the fact that the whole CM lies on each median.",
      r"Divide the lamina into narrow strips parallel to $MN$. Symmetry puts each strip's CM at its midpoint.",
      r"The strip midpoints lie on median $LP$, so the whole CM lies on $LP$. Strips parallel to the other sides put it on medians $MQ$ and $NR$ too.",
      r"The three medians meet at centroid $G$, so C is at $G$.",
      r"Check: $G$ lies on all three medians, as the three symmetry arguments require."], c=["cm-triangle"]),
    P("ct-ex3-p", r"**Example 6.3.** A uniform L-shaped lamina has mass 3 kg and consists of three 1 m by 1 m {{phy11-06-fig-6-11.squares|squares}}. Find C.", c=["cm-lamina"]),
    P("ct-ex3-fig-p", r"The {{phy11-06-fig-6-11.axes|axes}} meet at O. The three {{phy11-06-fig-6-11.squares|squares}} form the L-shaped plate, with corners F, E, D, B, A and O. Replace each square by its mass at its {{phy11-06-fig-6-11.parts|centre $C_1,C_2,C_3$}}, then find their {{phy11-06-fig-6-11.cm|combined centre C}}.", c=["cm-lamina"]),
    F("phy11-06-fig-6-11", "centre_of_mass",
      {"mode": "lamina", "letters": [{"at": [0, 2], "name": "F", "coord": "(0,2)"},
                                        {"at": [1, 2], "name": "E", "coord": "(1,2)"},
                                        {"at": [1, 1], "name": "D", "coord": "(1,1)"},
                                        {"at": [2, 1], "name": "B", "coord": "(2,1)"},
                                        {"at": [2, 0], "name": "A", "coord": "(2,0)"},
                                        {"at": [0, 0], "name": "O", "coord": "(0,0)"}], "build": True},
      r"Fig. 6.11: three unit squares form the L. Replace each square by its 1 kg mass at its centre.", c=["cm-lamina"]),
    FX("ct-f3", "Mass-weighted coordinates of the L-shaped lamina", r"X=\frac{\sum m_ix_i}{M},\qquad Y=\frac{\sum m_iy_i}{M}",
       r"Use each square's mass at its own centre.",
       where=[(r"m_i", "mass of square i, in kg"), (r"(x_i,y_i)", "coordinates of its centre from O, in m"),
              (r"M=\sum m_i", "total mass, in kg"), (r"(X,Y)", "coordinates of the whole lamina's CM, in m")],
       note=r"Each coordinate has unit m and dimension $[L]$.", c=["cm-lamina"]),
    SEE(EX("ct-ex3", r"Find the centre of mass of a uniform 3 kg L-shaped lamina made of three 1 m squares.", [
      r"**Which rule?** Replace each uniform square by its mass at its own centre, then use the weighted-coordinate formula.",
      r"Each square has mass $3/3=1\ \mathrm{kg}$. Their centres are $C_1=(1/2,1/2)$, $C_2=(3/2,1/2)$ and $C_3=(1/2,3/2)$ m.",
      r"$M=1+1+1=3\ \mathrm{kg}$. $X=[1(1/2)+1(3/2)+1(1/2)]/3=(5/2)/3=5/6\ \mathrm m$.",
      r"$Y=[1(1/2)+1(1/2)+1(3/2)]/3=(5/2)/3=5/6\ \mathrm m$.",
      r"Check: $X=Y$ places C on line OD, the reflection symmetry line of the L-shaped lamina. The two outer squares have equal masses and exchange places across $x=y$; the central square is symmetric too, so the mass distribution and C are symmetric about that line."], c=["cm-lamina"]),
      {"type": "faded", "label": "Your turn: change one square's mass", "data": {
        "title": "Same three squares: masses 2 kg, 1 kg, 1 kg", "problem": r"Find C when the three uniform squares have masses 2 kg, 1 kg and 1 kg, in the listed centre order.",
        "steps": [
          {"show": r"$C_1=(0.5,0.5)$, $C_2=(1.5,0.5)$, $C_3=(0.5,1.5)$ m; $M=2+1+1=4$ kg.", "say": "Keep the same centres and use each new mass."},
          {"show": r"$X=[2(0.5)+1(1.5)+1(0.5)]/4=3/4=0.75$ m.", "say": "Divide by the total mass, 4 kg.",
           "ask": {"prompt": "Which denominator belongs here?", "choices": ["4 kg", "3 squares", "1 kg"], "answer": 0,
                   "why": ["", "Count mass, not pieces.", "Include all three masses."]}},
          {"show": r"$Y=[2(0.5)+1(0.5)+1(1.5)]/4=3/4=0.75$ m; $(X,Y)=(0.75,0.75)$ m.", "say": "The answer stays on $x=y$, as required by the shape's symmetry.",
           "ask": {"prompt": "What is $Y$?", "choices": ["0.75 m", "1 m", "0.5 m"], "answer": 0,
                   "why": ["", "That divides the weighted sum by 3 squares instead of 4 kg.", "That is the lower squares' common y-coordinate and ignores the upper square's effect."]}}
        ], "result": r"$(X,Y)=(0.75,0.75)$ m"}}),
    P("ct-p8", r"If the three squares have different masses $a,b,c$ but each is still uniform, their centres stay the same and "
      r"$X=(a/2+3b/2+c/2)/(a+b+c)$, $Y=(a/2+b/2+3c/2)/(a+b+c)$. Do not assume equal weights.", c=["cm-lamina"]),
    CHK("ct-check", [
      ("A uniform ring has its centre of mass:", ["on the rim", "at its centre", "halfway from centre to rim", "at any point on a diameter"], 1,
       "Opposite equal elements cancel around the empty centre. The rim option assumes the CM must be matter; half a radius has no symmetry reason; a diameter is a line, not one point."),
      (r"For the uniform 4 kg rod from $x=1$ to $x=5$ m, using the original origin, $\int x\,dm$ is:",
       [r"$0\ \mathrm{kg\,m}$", r"$3\ \mathrm{kg\,m}$", r"$12\ \mathrm{kg\,m}$", r"$20\ \mathrm{kg\,m}$"], 2,
       r"$\int x\,dm=MX=4(3)=12\ \mathrm{kg\,m}$. Zero assumes the origin is at C; 3 m is just X; 20 uses the end coordinate for all the mass."),
    ], explain=("Why does a uniform thin rod have its centre of mass at its geometric centre?",
      ["Place the origin at the geometric centre.", r"Reflection symmetry pairs equal elements $dm$ at $x$ and $-x$.",
       r"Each pair contributes $x\,dm+(-x)\,dm=0$.", "Thus the integral is zero and C is at that origin."]), c=["cm-continuous-mean", "cm-symmetry"]),
]

CONCEPTS = {
    "cm-particle-mean": con("cm-f1", "Mass-weighted mean", "Multiply each coordinate by its own mass before dividing by total mass."),
    "cm-n-particles": con("cm-f2", "N-particle centre of mass", "Use the same origin and total mass for every coordinate."),
    "cm-coordinates": con("cm-f3", "Coordinate method", "Calculate each coordinate using its corresponding weighted positions."),
    "cm-vector": con("cm-f4", "Vector centre of mass", "Add mass times position as vectors, component by component."),
    "cm-continuous-mean": con("ct-f2", "Continuous mass mean", "Replace the particle sum by an integral over all mass."),
    "cm-symmetry": con("ct-list1", "Symmetry and centre of mass", "Pair equal mass elements at reflected positions; their weighted positions cancel."),
    "cm-triangle": con("ct-ex2", "Triangular lamina", "The uniform triangle's CM lies at the intersection of its medians."),
    "cm-lamina": con("ct-f3", "Composite lamina", "Replace each uniform part by its mass at its own centre."),
}

RECAP = [
    r"For particles, $\mathbf R=\sum m_i\mathbf r_i/M$; each coordinate is measured from the same origin.",
    r"Unequal masses pull C toward the heavier mass; equal masses at two positions put C midway between them.",
    r"If the origin is at C, $\sum m_i\mathbf r_i=0$ for particles and $\int\mathbf r\,dm=0$ for continuous matter.",
    r"For a continuous body, $\mathbf R=M^{-1}\int\mathbf r\,dm$; use small mass elements and integrate their weighted positions.",
    r"Reflection symmetry puts a uniform rod, ring, disc, sphere or thick rod's CM at its geometric centre.",
    r"A uniform triangular lamina's CM is its centroid, where the medians meet; an L-shaped lamina can be split into weighted pieces.",
]

NOTE = note("6.2", TOPIC_ID, "Centre of mass", [sub(*S1, particles), sub(*S2, continuous)], CONCEPTS, RECAP,
            intro_title="Find the balance point")
NOTE["author"] = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
