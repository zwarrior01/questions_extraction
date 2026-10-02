from build import *

# ============================================================== 3.5 Resolution of vectors
resolve = [
    P("rs-p1", r"Adding vectors combines them into one. **Resolving** does the reverse: it splits one vector into two (or three) "
               r"vectors along chosen directions that **add back to it**. These pieces are its **components**, and they turn "
               r"vector problems into ordinary arithmetic.", c=["resolution"]),
    D("rs-d1", "Resolution along two given vectors", r"If {{@fig-3-8/a:a|$\mathbf{a}$}} and {{@fig-3-8/a:b|$\mathbf{b}$}} are any two non-zero vectors in a plane with "
      r"different directions, every vector {{@fig-3-8/b:A|$\mathbf{A}$}} in that plane can be written as $\mathbf{A} = \lambda\mathbf{a} + \mu\mathbf{b}$, "
      r"with $\lambda$ and $\mu$ real numbers. {{@fig-3-8/b:λa|$\lambda\mathbf{a}$}} and {{@fig-3-8/b:μb|$\mu\mathbf{b}$}} are the "
      r"**component vectors** of $\mathbf{A}$ "
      r"along $\mathbf{a}$ and $\mathbf{b}$.", r"\mathbf{A} = \lambda\mathbf{a} + \mu\mathbf{b}",
      quick=r"$\mathbf{A} = \lambda\mathbf{a} + \mu\mathbf{b}$ for any two non-collinear $\mathbf{a}$, $\mathbf{b}$ in the plane.", c=["resolution"]),
    BF("phy11-03-fig-3-8", r"(a) Two non-collinear vectors {{@fig-3-8/a:a|$\mathbf{a}$}} and {{@fig-3-8/a:b|$\mathbf{b}$}}. (b) Through O draw a "
       r"line parallel to $\mathbf{a}$, through P a line parallel to $\mathbf{b}$; they meet at Q. Then {{@fig-3-8/b:A|$\mathbf{A}$}} $= "
       r"\mathbf{OQ} + \mathbf{QP} =$ {{@fig-3-8/b:λa|$\lambda\mathbf{a}$}} + {{@fig-3-8/b:μb|$\mu\mathbf{b}$}}.",
       c=["resolution"]),
    P("rs-p2", r"Any two directions work, but the most convenient pair is **two perpendicular axes**, $x$ and $y$. To describe "
               r"directions along the axes we use unit vectors.", c=["unit-vector"]),
]

unit = [
    D("uv-d1", "Unit vector", r"A vector of **magnitude 1** that only marks a direction. It has **no unit and no dimension**. The unit "
      r"vector along a vector $\mathbf{A}$ is $\hat{n} = \dfrac{\mathbf{A}}{|\mathbf{A}|}$, so that $\mathbf{A} = |\mathbf{A}|\,\hat{n}$: "
      r"\"how much\" times \"which way\".", r"\hat{n} = \frac{\mathbf{A}}{|\mathbf{A}|}, \qquad \mathbf{A} = |\mathbf{A}|\,\hat{n}",
      quick=r"Unit vector: magnitude 1, no unit, direction only; $\hat{n} = \mathbf{A}/A$.", c=["unit-vector"]),
    L("uv-l1", [
        r"{{@fig-3-9/a:î|$\hat{i}$}}, {{@fig-3-9/a:ĵ|$\hat{j}$}}, {{@fig-3-9/a:k̂|$\hat{k}$}}: unit vectors along the $x$-, $y$- and "
        r"$z$-axes (printed bold with a cap).",
        r"Each has magnitude 1: $|\hat{i}| = |\hat{j}| = |\hat{k}| = 1$ (Eq. 3.9).",
        "They are mutually perpendicular, and form a right-handed set.",
        r"Multiplying a unit vector by a number gives a vector of that size in that direction: $5\hat{i}$ is 5 units along $+x$.",
        r"For motion in a plane (this chapter) only two of them, $\hat{i}$ and $\hat{j}$, are needed.",
    ], title=r"The axis unit vectors $\hat{i}$, $\hat{j}$, $\hat{k}$", quick=r"$\hat{i}$, $\hat{j}$, $\hat{k}$: magnitude 1, along x, y, z, mutually perpendicular.",
       c=["unit-vector"]),
    BF("phy11-03-fig-3-9", r"(a) Unit vectors {{@fig-3-9/a:î|$\hat{i}$}}, {{@fig-3-9/a:ĵ|$\hat{j}$}}, {{@fig-3-9/a:k̂|$\hat{k}$}} along the axes. "
       r"(b) {{@fig-3-9/b:A|$\mathbf{A}$}} resolved into {{@fig-3-9/b:A_1|$\mathbf{A_1}$}} along $x$ and {{@fig-3-9/b:A_2|$\mathbf{A_2}$}} along $y$. "
       r"(c) {{@fig-3-9/c:A_x î|$\mathbf{A_1} = A_x\hat{i}$}} and {{@fig-3-9/c:A_y ĵ|$\mathbf{A_2} = A_y\hat{j}$}}.", c=["components"]),
    TRAP("uv-tr1", r"A unit vector has **no unit** (it is a pure direction). \"Unit vector has dimension\" is false: dividing $\mathbf{A}$ "
                   r"by its own magnitude cancels the unit.", quick="Unit vector: magnitude 1, dimensionless, no unit.", c=["unit-vector"]),
]

rect = [
    D("rc-d1", "Rectangular components", r"Drop {{@extra-resolve:construction|perpendiculars}} from the head of {{@extra-resolve:A|$\mathbf{A}$}} to the axes. Then "
      r"$\mathbf{A} = A_x\hat{i} + A_y\hat{j}$ ({{@fig-3-9/c:A_x î|$A_x\hat{i}$}} along $x$, {{@fig-3-9/c:A_y ĵ|$A_y\hat{j}$}} along $y$), "
      r"where the numbers $A_x$ and $A_y$ are the {{@extra-resolve:components|**x- and y-components**}}. If $\mathbf{A}$ "
      r"makes angle $\theta$ with the $x$-axis: $A_x = A\cos\theta$, $A_y = A\sin\theta$.",
      r"\mathbf{A} = A_x\hat{i} + A_y\hat{j},\quad A_x = A\cos\theta,\quad A_y = A\sin\theta",
      quick=r"$A_x = A\cos\theta$, $A_y = A\sin\theta$ ($\theta$ from the $x$-axis).", c=["components"]),
    BF("phy11-03-extra-resolve", r"{{@extra-resolve:components|$A_x = A\cos\theta$ and $A_y = A\sin\theta$}}. Turn $\theta$ past $90^\circ$ "
       r"and watch $A_x$ become negative. Play drops {{@extra-resolve:construction|the perpendiculars}} from the head of "
       r"{{@extra-resolve:A|$\mathbf{A}$}} onto the axes.", c=["components"]),
    FX("rc-fx", "Magnitude and direction from components", r"A = \sqrt{A_x^2 + A_y^2}, \qquad \tan\theta = \frac{A_y}{A_x}",
       quick=r"$A = \sqrt{A_x^2 + A_y^2}$, $\tan\theta = A_y/A_x$.",
       where=[["A", "magnitude of the vector"], ["A_x, A_y", "its x- and y-components (numbers, may be negative)"], [r"\theta", "angle of the vector with the +x axis"]],
       note=r"The two descriptions are equivalent: (magnitude, angle) ↔ (components). Squaring and adding $A\cos\theta$ and $A\sin\theta$ gives $A^2$.",
       c=["components"]),
    T("rc-t1", [r"$\theta$ (from $+x$)", r"$A_x = A\cos\theta$", r"$A_y = A\sin\theta$", "Quadrant"], [
        [r"$0^\circ$ to $90^\circ$", "+", "+", "I"],
        [r"$90^\circ$ to $180^\circ$", "−", "+", "II"],
        [r"$180^\circ$ to $270^\circ$", "−", "−", "III"],
        [r"$270^\circ$ to $360^\circ$", "+", "−", "IV"],
    ], title="Components can be positive, negative or zero", quick="Signs of components follow the quadrant of the vector.", c=["components"]),
    TRAP("rc-tr1", r"A component like $A_x$ is a **number** (a scalar, with a sign), not a vector. The **component vector** is "
                   r"$A_x\hat{i}$. And $\tan\theta = A_y/A_x$ alone cannot tell quadrant I from III: check the signs of $A_x$ and $A_y$.",
         quick=r"$A_x$ is a signed number; $A_x\hat{i}$ is the vector. Use the signs to pick the quadrant.", c=["components"]),
    P("rc-p2", r"**In three dimensions** the idea is the same, with a third axis. If $\mathbf{A}$ makes angles $\alpha$, $\beta$, $\gamma$ with "
               r"the $x$-, $y$- and $z$-axes (angles in space):", c=["components-3d"]),
    FX("rc-fx3", "Components in three dimensions", r"\mathbf{A} = A_x\hat{i} + A_y\hat{j} + A_z\hat{k},\quad A = \sqrt{A_x^2 + A_y^2 + A_z^2}",
       quick=r"$A_x = A\cos\alpha$, $A_y = A\cos\beta$, $A_z = A\cos\gamma$; $A = \sqrt{A_x^2 + A_y^2 + A_z^2}$.",
       where=[[r"A_x = A\cos\alpha", r"angle $\alpha$ with the $x$-axis"], [r"A_y = A\cos\beta", r"angle $\beta$ with the $y$-axis"],
              [r"A_z = A\cos\gamma", r"angle $\gamma$ with the $z$-axis"]],
       note=r"The position vector of a point $(x, y, z)$ is $\mathbf{r} = x\hat{i} + y\hat{j} + z\hat{k}$ (Eq. 3.17).", c=["components-3d"]),
    EX("rc-ex1", r"Can 9 N and 1 N be the rectangular components of a 10 N force? What about 6 N and 8 N?", [
        r"Rectangular components are perpendicular, so they must satisfy $F^2 = F_x^2 + F_y^2$.",
        r"$6^2 + 8^2 = 36 + 64 = 100 = 10^2$: **yes**, 6 N and 8 N work.",
        r"$9^2 + 1^2 = 82 \ne 100$: **no**. (9 + 1 = 10 would only be true for components along the same line, which are not rectangular.)",
    ], c=["components"]),
    EX("rc-ex2", r"A ball is thrown at 10 m/s at $60^\circ$ above the horizontal. Find the horizontal and vertical components of its velocity.", [
        r"$v_x = v\cos 60^\circ = 10 \times 0.5 = 5$ m/s.",
        r"$v_y = v\sin 60^\circ = 10 \times 0.866 = 8.66$ m/s.",
        r"Check: $\sqrt{5^2 + 8.66^2} = \sqrt{25 + 75} = 10$ m/s.",
    ], c=["components"]),
    TOP("rc-top", "When is the x-component of a vector largest?", "When the vector is long.",
        r"For a given magnitude $A$, $A_x = A\cos\theta$ is largest when $\cos\theta = 1$, i.e. $\theta = 0^\circ$: the vector points along the "
        r"$+x$ axis and $A_x = A$. At $90^\circ$ it is zero; at $180^\circ$ it is $-A$.",
        r"The topper fixes the magnitude and reasons from $\cos\theta$, naming the angle and the value.", c=["components"]),
    CHK("rc-chk", [
        (r"A vector of magnitude 10 makes $30^\circ$ with the $x$-axis. Its $y$-component is:", ["8.66", "5", "10", "0"], 1,
         r"$A_y = A\sin 30^\circ = 10 \times 0.5 = 5$."),
        (r"$\mathbf{A} = 3\hat{i} - 4\hat{j}$. Its magnitude and the quadrant it lies in are:", ["5, quadrant IV", "7, quadrant I", "5, quadrant II", "1, quadrant IV"], 0,
         r"$\sqrt{9 + 16} = 5$; $A_x > 0$, $A_y < 0$ means quadrant IV."),
        ("The unit vector along $3\\hat{i} + 4\\hat{j}$ is:", [r"$3\hat{i} + 4\hat{j}$", r"$0.6\hat{i} + 0.8\hat{j}$", r"$\hat{i} + \hat{j}$", r"$0.75\hat{i} + \hat{j}$"], 1,
         r"Divide by the magnitude 5: $(3\hat{i} + 4\hat{j})/5$."),
    ], explain=(r"Explain why $A_x$ and $A_y$ are scalars while $A_x\hat{i}$ and $A_y\hat{j}$ are vectors.", [
        r"$A_x = A\cos\theta$ is a signed number with a unit but no direction of its own",
        r"Multiplying it by the unit vector $\hat{i}$ gives a vector of that size along the $x$-axis",
        r"$A_x\hat{i}$ and $A_y\hat{j}$ add by the triangle law to give $\mathbf{A}$",
        "The sign of the component tells which way along the axis the component vector points"])),
]

concepts_35 = {
    "resolution": con("rs-d1", "Resolving a vector", "A = λa + μb along any two non-collinear vectors in the plane."),
    "unit-vector": con("uv-d1", "Unit vector", "Magnitude 1, no unit; n̂ = A/A; î, ĵ, k̂ along the axes."),
    "components": con("rc-d1", "Rectangular components", "Ax = A cos θ, Ay = A sin θ; A = √(Ax² + Ay²); tan θ = Ay/Ax."),
    "components-3d": con("rc-fx3", "Components in 3D", "Ax = A cos α, Ay = A cos β, Az = A cos γ."),
}

NOTE_35 = note("3.5", "5fcae111-c9ab-48e0-bb12-3b2d1c68f12d", "Resolution of vectors", [
    sub("resolution", "407e7cc9-497d-45db-b2ea-9c09199d9ed1", "Resolving a vector into components", resolve + unit + rect),
], concepts_35, [
    r"Any vector in a plane can be written $\lambda\mathbf{a} + \mu\mathbf{b}$ along two non-collinear vectors.",
    r"Unit vector: magnitude 1, no unit; $\hat{n} = \mathbf{A}/A$; $\hat{i}$, $\hat{j}$, $\hat{k}$ along the axes.",
    r"$\mathbf{A} = A_x\hat{i} + A_y\hat{j}$ with $A_x = A\cos\theta$, $A_y = A\sin\theta$.",
    r"$A = \sqrt{A_x^2 + A_y^2}$, $\tan\theta = A_y/A_x$ (signs give the quadrant).",
    r"Components are signed numbers; $A_x\hat{i}$ is the component vector.",
    r"3D: $A_x = A\cos\alpha$, $A_y = A\cos\beta$, $A_z = A\cos\gamma$; $A = \sqrt{A_x^2 + A_y^2 + A_z^2}$.",
])

# ============================================================== 3.6 Vector addition: analytical method
analytic = [
    P("an-p1", r"Drawing is good for seeing a sum, but slow and only as accurate as your ruler. With components, adding vectors is "
               r"just **adding numbers, axis by axis**.", c=["add-components"]),
    DER("an-der", "Adding two vectors by components", r"$\mathbf{A} = A_x\hat{i} + A_y\hat{j}$ and $\mathbf{B} = B_x\hat{i} + B_y\hat{j}$",
        [(r"\mathbf{R} = \mathbf{A} + \mathbf{B} = (A_x\hat{i} + A_y\hat{j}) + (B_x\hat{i} + B_y\hat{j})", "write both in components"),
         (r"\mathbf{R} = (A_x + B_x)\hat{i} + (A_y + B_y)\hat{j}", "regroup: vector addition is commutative and associative"),
         (r"\mathbf{R} = R_x\hat{i} + R_y\hat{j}", "compare with the general form of R")],
        r"R_x = A_x + B_x,\qquad R_y = A_y + B_y", quick=r"$R_x = A_x + B_x$, $R_y = A_y + B_y$ (and $R_z = A_z + B_z$ in 3D).",
        c=["add-components"]),
    L("an-l1", [
        "Resolve every vector into $x$- and $y$- (and $z$-) components, with signs.",
        "Add (or subtract) the components axis by axis. For $\\mathbf{T} = \\mathbf{a} + \\mathbf{b} - \\mathbf{c}$: $T_x = a_x + b_x - c_x$, and so on.",
        r"In three dimensions add the third axis too: $R_x = A_x + B_x$, $R_y = A_y + B_y$, $R_z = A_z + B_z$ (Eq. 3.22).",
        r"Magnitude: $R = \sqrt{R_x^2 + R_y^2}$.",
        r"Direction: $\tan\theta = R_y/R_x$, with the quadrant from the signs.",
    ], style="number", title="Any number of vectors, step by step", c=["add-components"]),
    EX("an-ex1", r"Find $\mathbf{A} + \mathbf{B}$ and $\mathbf{A} - \mathbf{B}$ for $\mathbf{A} = 2\hat{i} + 3\hat{j}$ and $\mathbf{B} = \hat{i} - 4\hat{j}$.", [
        r"$\mathbf{A} + \mathbf{B} = (2 + 1)\hat{i} + (3 - 4)\hat{j} = 3\hat{i} - \hat{j}$; magnitude $\sqrt{9 + 1} = \sqrt{10} \approx 3.16$.",
        r"$\mathbf{A} - \mathbf{B} = (2 - 1)\hat{i} + (3 + 4)\hat{j} = \hat{i} + 7\hat{j}$; magnitude $\sqrt{1 + 49} = \sqrt{50} \approx 7.07$.",
    ], c=["add-components"]),
    TIP("an-tip", r"Before adding, sketch the vectors roughly. A sketch tells you the expected quadrant of the answer, which catches "
                  r"sign mistakes in the components."),
    CHK("an-chk", [
        (r"$\mathbf{a} = \hat{i} + 2\hat{j}$, $\mathbf{b} = 3\hat{i} - \hat{j}$, $\mathbf{c} = 2\hat{i} + \hat{j}$. The x-component of $\mathbf{a} + \mathbf{b} - \mathbf{c}$ is:",
         ["6", "2", "0", "−2"], 1, r"$1 + 3 - 2 = 2$."),
        (r"The magnitude of $(\hat{i} + \hat{j}) + (\hat{i} - \hat{j})$ is:", ["0", r"$\sqrt{2}$", "2", "4"], 2,
         r"The sum is $2\hat{i}$, of magnitude 2."),
    ]),
]

cosines = [
    P("lc-p1", r"Often you know two vectors only by their **magnitudes and the angle $\theta$ between them** (tails together), not by "
               r"their components. Geometry then gives the resultant directly.", c=["law-of-cosines"]),
    BF("phy11-03-fig-3-10", r"{{@fig-3-10:A|$\mathbf{OP} = \mathbf{A}$}} and {{@fig-3-10:B|$\mathbf{OQ} = \mathbf{B}$}} at angle $\theta$; "
       r"{{@fig-3-10:R|$\mathbf{OS} = \mathbf{R}$}}. "
       r"SN ⟂ ON and PM ⟂ OS give the law of cosines and the law of sines.", c=["law-of-cosines"]),
    DER("lc-der", "Law of cosines (Example 3.2)", r"magnitudes $A$, $B$ and the angle $\theta$ between $\mathbf{A}$ and $\mathbf{B}$",
        [(r"OS^2 = ON^2 + SN^2", r"right-angled triangle OSN (Pythagoras); OS is {{@fig-3-10:R|the resultant $\mathbf{R}$}}"),
         (r"ON = OP + PN = A + B\cos\theta", r"OP is {{@fig-3-10:A|$\mathbf{A}$}}; PS is parallel and equal to {{@fig-3-10:B|$\mathbf{B}$}}, and PN is its projection"),
         (r"SN = B\sin\theta", "the height of S above the line OP"),
         (r"R^2 = (A + B\cos\theta)^2 + (B\sin\theta)^2", "substitute"),
         (r"R^2 = A^2 + B^2(\cos^2\theta + \sin^2\theta) + 2AB\cos\theta", "expand"),
         (r"R^2 = A^2 + B^2 + 2AB\cos\theta", r"$\cos^2\theta + \sin^2\theta = 1$")],
        r"R = \sqrt{A^2 + B^2 + 2AB\cos\theta}", quick=r"$R = \sqrt{A^2 + B^2 + 2AB\cos\theta}$ ($\theta$ = angle between the vectors, tails together).",
        c=["law-of-cosines"]),
    FX("lc-fx1", "Direction of the resultant", r"\tan\alpha = \frac{B\sin\theta}{A + B\cos\theta}",
       quick=r"$\tan\alpha = \dfrac{B\sin\theta}{A + B\cos\theta}$, $\alpha$ = angle of $\mathbf{R}$ with $\mathbf{A}$.",
       where=[[r"\alpha", r"angle between {{@fig-3-10:R|$\mathbf{R}$}} and {{@fig-3-10:A|$\mathbf{A}$}}"], [r"B\sin\theta", "SN, the height"], [r"A + B\cos\theta", "ON, the base"]],
       note=r"Also $\sin\alpha = \dfrac{B}{R}\sin\theta$ (Eq. 3.24e).", c=["law-of-cosines"]),
    FX("lc-fx2", "Law of sines", r"\frac{R}{\sin\theta} = \frac{A}{\sin\beta} = \frac{B}{\sin\alpha}",
       quick=r"$\dfrac{R}{\sin\theta} = \dfrac{A}{\sin\beta} = \dfrac{B}{\sin\alpha}$.",
       where=[[r"\alpha", r"angle between $\mathbf{R}$ and $\mathbf{A}$"], [r"\beta", r"angle between $\mathbf{R}$ and $\mathbf{B}$"]],
       note="Each side of the triangle divided by the sine of the angle opposite it gives the same number (Eq. 3.24d).", c=["law-of-sines"]),
    T("lc-t1", [r"Angle $\theta$", r"$\cos\theta$", r"Resultant $R$", "Remark"], [
        [r"$0^\circ$ (same direction)", "1", r"$A + B$", "**largest** possible"],
        [r"$90^\circ$ (perpendicular)", "0", r"$\sqrt{A^2 + B^2}$", "Pythagoras"],
        [r"$120^\circ$, with $A = B$", r"$-\tfrac{1}{2}$", r"$A$", "two equal vectors at 120° give a resultant of the same size"],
        [r"$180^\circ$ (opposite)", "−1", r"$|A - B|$", "**smallest** possible"],
    ], title="Special cases worth knowing", quick=r"$|A - B| \le R \le A + B$; $\theta = 90^\circ$: $R = \sqrt{A^2 + B^2}$.",
       c=["resultant-range"]),
    FX("lc-fx3", "Range of the resultant", r"|A - B| \le |\mathbf{A} + \mathbf{B}| \le A + B",
       quick=r"The resultant of $A$ and $B$ lies between $|A - B|$ and $A + B$.",
       note=r"Since $\cos\theta$ runs from $-1$ to $+1$, $R$ runs from $|A - B|$ (opposite) to $A + B$ (together). Two forces of 10 N and 6 N can give 4 N to 16 N, never 3 N or 17 N.",
       c=["resultant-range"]),
    P("lc-p2", r"For the **difference** $\mathbf{A} - \mathbf{B}$, replace $\mathbf{B}$ by $-\mathbf{B}$: the angle becomes $180^\circ - \theta$ "
               r"and $\cos$ changes sign, so $|\mathbf{A} - \mathbf{B}| = \sqrt{A^2 + B^2 - 2AB\cos\theta}$. Comparing the two: "
               r"$|\mathbf{A} + \mathbf{B}| = |\mathbf{A} - \mathbf{B}|$ exactly when $\cos\theta = 0$, i.e. ==the vectors are perpendicular==.",
      c=["law-of-cosines"]),
    EX("lc-ex1", r"**Example 3.3** A motorboat heads north at 25 km/h; the water current is 10 km/h towards $60^\circ$ east of south. "
                 r"Find the resultant velocity of the boat.", [
        r"Angle between {{@fig-3-11:v_b|the boat's velocity $\mathbf{v_b}$}} (north) and {{@fig-3-11:v_c|the current $\mathbf{v_c}$}} "
        r"(60° east of south) is $180^\circ - 60^\circ = 120^\circ$.",
        r"Law of cosines: $R = \sqrt{25^2 + 10^2 + 2(25)(10)\cos 120^\circ} = \sqrt{625 + 100 - 250} = \sqrt{475} \approx 21.8$ km/h.",
        r"Law of sines for the direction: $\sin\phi = \dfrac{v_c}{R}\sin 120^\circ = \dfrac{10 \times 0.866}{21.8} \approx 0.397$, so $\phi \approx 23.4^\circ$.",
        r"{{@fig-3-11:R|The boat moves}} at about **22 km/h, 23.4° east of north**. Check by components: north $25 - 10\cos 60^\circ = 20$, east $10\sin 60^\circ = 8.66$, "
        r"$\tan\phi = 8.66/20$ gives the same angle.",
    ], c=["law-of-sines"]),
    BF("phy11-03-fig-3-11", r"The boat's velocity {{@fig-3-11:v_b|$\mathbf{v_b}$}} (north) and the current {{@fig-3-11:v_c|$\mathbf{v_c}$}} "
       r"(60° east of south) add to {{@fig-3-11:R|$\mathbf{R}$}}, "
       r"about 21.8 km/h at 23.4° east of north.", c=["law-of-sines"]),
    TRAP("lc-tr1", r"In $R^2 = A^2 + B^2 + 2AB\cos\theta$, $\theta$ is the angle between the vectors **with their tails together**. In the "
                   r"motorboat problem it is $120^\circ$, not $60^\circ$; using $60^\circ$ gives 31.2 km/h, which is wrong.",
         quick=r"Use the tail-to-tail angle in the law of cosines.", c=["law-of-cosines"]),
    TOP("lc-top", r"Two vectors of equal magnitude $A$ have a resultant of magnitude $A$. Find the angle between them.",
        r"Using the formula, $\theta = 120^\circ$.",
        r"$A^2 = A^2 + A^2 + 2A^2\cos\theta$ gives $\cos\theta = -\tfrac{1}{2}$, so $\theta = 120^\circ$. Check: for equal vectors "
        r"$R = 2A\cos(\theta/2) = 2A\cos 60^\circ = A$.",
        r"The topper shows the substitution and checks with the equal-vector shortcut $R = 2A\cos(\theta/2)$.", c=["resultant-range"]),
    CHK("lc-chk", [
        ("Forces of 8 N and 15 N give a resultant of 17 N. The angle between them is:", ["0°", "60°", "90°", "120°"], 2,
         r"$17^2 = 289 = 64 + 225$: Pythagoras holds, so $\cos\theta = 0$."),
        ("Two forces of 10 N and 6 N act on a body in unknown directions. The resultant could be:", ["3 N", "17 N", "15 N", "2 N"], 2,
         "Only values from 4 N to 16 N are possible."),
        (r"If $|\mathbf{A} + \mathbf{B}| = |\mathbf{A} - \mathbf{B}|$, the angle between $\mathbf{A}$ and $\mathbf{B}$ is:", ["0°", "45°", "90°", "180°"], 2,
         r"Equal squares need $2AB\cos\theta = -2AB\cos\theta$, so $\cos\theta = 0$."),
    ], explain=("Explain why the resultant of two vectors can never exceed the sum of their magnitudes.", [
        r"$R^2 = A^2 + B^2 + 2AB\cos\theta$ and $\cos\theta \le 1$",
        r"So $R^2 \le A^2 + B^2 + 2AB = (A + B)^2$, i.e. $R \le A + B$",
        r"Equality holds only when $\theta = 0$, the vectors pointing the same way",
        "Geometrically: one side of a triangle is shorter than the other two together"])),
]

concepts_36 = {
    "add-components": con("an-der", "Adding by components", "Rx = Ax + Bx, Ry = Ay + By; then R and θ."),
    "law-of-cosines": con("lc-der", "Law of cosines", "R² = A² + B² + 2AB cos θ, θ tail to tail."),
    "law-of-sines": con("lc-fx2", "Law of sines", "R/sin θ = A/sin β = B/sin α."),
    "resultant-range": con("lc-fx3", "Range of the resultant", "|A − B| ≤ R ≤ A + B."),
}

NOTE_36 = note("3.6", "a12e3f89-8d8a-45c5-bc95-0c1f4e8b9583", "Vector addition — analytical method", [
    sub("components-addition", "992cd118-8686-4fdf-9730-8d5f303dc82f", "Adding vectors by their components", analytic),
    sub("cosine-sine-laws", "dad6a773-12ba-4515-beee-1d87b8223098", "Law of cosines and law of sines for the resultant", cosines),
], concepts_36, [
    r"Add vectors axis by axis: $R_x = A_x + B_x$, $R_y = A_y + B_y$ ($R_z$ in 3D).",
    r"Then $R = \sqrt{R_x^2 + R_y^2}$ and $\tan\theta = R_y/R_x$.",
    r"Law of cosines: $R^2 = A^2 + B^2 + 2AB\cos\theta$ ($\theta$ tail to tail).",
    r"Direction: $\tan\alpha = B\sin\theta/(A + B\cos\theta)$; law of sines $R/\sin\theta = A/\sin\beta = B/\sin\alpha$.",
    r"$|A - B| \le R \le A + B$; perpendicular: $R = \sqrt{A^2 + B^2}$.",
    r"$|\mathbf{A} + \mathbf{B}| = |\mathbf{A} - \mathbf{B}|$ only when the vectors are perpendicular.",
])
