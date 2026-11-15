"""6.5 Vector product of two vectors, taught through one door and one push."""
from build import *

TOPIC_ID = "24893d23-2722-46e8-a395-1784d3402575"
SUB_KEY = "definition-properties-and-right-hand-rul"
SUB_ID = "e25b2d35-9c51-4b72-807b-8c4abfc20964"
SUB_NAME = "Definition, Properties, and Right-Hand Rule of Vector Product"

FIG_615 = {
    "columns": 2,
    "sequence": True,
    "panels": [
        {"tool": "cross_product", "params": {"mode": "screw"}, "caption": "right-handed screw"},
        {"tool": "cross_product", "params": {"mode": "hand"}, "caption": "right hand"},
    ],
}
FIG_ORDER = {
    "columns": 2,
    "sequence": True,
    "panels": [
        {"tool": "cross_product", "params": {"mode": "plain"}, "caption": "a × b"},
        {"tool": "cross_product", "params": {"mode": "plain", "reverse": True}, "caption": "b × a"},
    ],
}

DOOR_LAB_PRESETS = [
    {"label": "Along", "values": {"theta": 0}},
    {"label": "Slanting", "values": {"theta": 30}},
    {"label": "Across", "values": {"theta": 90}},
    {"label": "Opposite along", "values": {"theta": 180}},
]

blocks = [
    P("cross-picture", r"A door is hinged at O. The position vector $\mathbf r$ points from the hinge O to the handle and has magnitude $2\ \mathrm m$; the hand pushes with force of magnitude $|\mathbf F|=3\ \mathrm N$. The turning effect of a force about a point is its **moment of force**, also called **torque**. The arrows $\mathbf r$ and $\mathbf F$ describe the door and push; their product gives the turning vector $\boldsymbol\tau$. Force and displacement also make work, a **scalar product**: a scalar has magnitude only, so the answer is a number. A **vector product** gives a vector, with magnitude and direction. Moment of force and angular momentum, a vector quantity describing motion about a point, are examples of vector products in rotational motion. First push across the door, then along it. **Predict first:** which push turns the door, and which way does the turning vector point?"),

    D("cross-definition", "Vector product", r"A vector product of two vectors $\mathbf a$ and $\mathbf b$ is a vector $\mathbf c$ such that (i) magnitude of $\mathbf c=c=ab\sin\theta$, where $a$ and $b$ are magnitudes of $\mathbf a$ and $\mathbf b$ and $\theta$ is the angle between the two vectors; (ii) $\mathbf c$ is perpendicular to the plane containing $\mathbf a$ and $\mathbf b$; (iii) if we take a right handed screw with its head lying in the plane of $\mathbf a$ and $\mathbf b$ and the screw perpendicular to this plane, and if we turn the head in the direction from $\mathbf a$ to $\mathbf b$, then the tip of the screw advances in the direction of $\mathbf c$. Here perpendicular means at $90^\circ$, and the plane is the flat surface containing both vectors. The sign $\times$ is a cross, so a vector product is also called a cross product.", latex=r"\mathbf c=\mathbf a\times\mathbf b", quick=r"Cross product: size $ab\sin\theta$; direction perpendicular by the right-hand rule.", c=["cross-definition", "cross-direction"]),

    FX("cross-size", "Magnitude and units of the vector product", r"|\mathbf c|=ab\sin\theta", r"$|\mathbf c|=ab\sin\theta$; for the door, $|\boldsymbol\tau|=rF\sin\theta$.",
       where=[(r"\mathbf c=\mathbf a\times\mathbf b", r"resulting vector; for the door, $\boldsymbol\tau=\mathbf r\times\mathbf F$"),
              (r"\mathbf a,\ \mathbf b", "first and second input vectors"),
              (r"a,\ b", "magnitudes (sizes) of the first and second vectors"),
              (r"\theta", r"smaller included angle between the two vectors, from $0^\circ$ to $180^\circ$")],
       note=r"Units and dimensions are the products of the input units and dimensions. For $\mathbf r$ in m and $\mathbf F$ in N, $\boldsymbol\tau$ is in N m with dimensions $[\mathrm{ML^2T^{-2}}]$.", c=["cross-size", "cross-zero"]),
    P("cross-why", r"Why the sine? Split $\mathbf b$ into a part along $\mathbf a$ and a part at right angles to it. The parallel part contributes nothing to the cross product. Only the perpendicular part, of size $b\sin\theta$, counts, so $|\mathbf c|=a(b\sin\theta)$. With fixed nonzero magnitudes, the result is zero at $0^\circ$ and $180^\circ$, and largest at $90^\circ$. For our door, across the door gives $2\times3\times\sin90^\circ=6\ \mathrm{N\,m}$, a $30^\circ$ push gives $2\times3\times0.5=3\ \mathrm{N\,m}$, and a push along it gives $2\times3\times\sin0^\circ=0$." , c=["cross-size", "cross-zero"]),

    P("cross-screw-picture", r"Place {{phy11-06-fig-6-15-a.a|$\mathbf a$}} and {{phy11-06-fig-6-15-a.b|$\mathbf b$}} tail to tail in their {{phy11-06-fig-6-15-a.plane|plane}}. Turn the head of the {{phy11-06-fig-6-15-a.screw|right-handed screw}} from $\mathbf a$ towards $\mathbf b$ through the smaller {{phy11-06-fig-6-15-a.angle|angle $\theta$}}: its tip advances along {{phy11-06-fig-6-15-a.c|$\mathbf c$}}. Alternatively, in the {{phy11-06-fig-6-15-b.plane|plane}}, curl the fingers of the {{phy11-06-fig-6-15-b.hand|right hand}} from {{phy11-06-fig-6-15-b.a|$\mathbf a$}} to {{phy11-06-fig-6-15-b.b|$\mathbf b$}} through {{phy11-06-fig-6-15-b.angle|$\theta$}}; the stretched thumb gives {{phy11-06-fig-6-15-b.c|$\mathbf c$}}. The two angles between the vectors are $\theta$ and $360^\circ-\theta$. Use the smaller angle, less than $180^\circ$, to turn the screw or curl the fingers. At $0^\circ$ or $180^\circ$, the result is zero and has no direction."),
    F("phy11-06-fig-6-15", "panels", FIG_615, "Play: turn from the first vector to the second; the screw tip or thumb gives the product direction."),

    P("door-lab-predict", r"Back to the door. Keep $r=2\ \mathrm m$ and $F=3\ \mathrm N$ fixed. The {{door-cross-lab.plane|shaded plane}} contains {{door-cross-lab.a|$\mathbf r$, the position vector}} and {{door-cross-lab.b|$\mathbf F$, the push}}; the displayed {{door-cross-lab.angle|angle}} is $\theta$. This is a vector scene, not a door. **Predict:** at $30^\circ$, $90^\circ$ and $180^\circ$, what happens to the size and direction of $\mathbf r\times\mathbf F$?"),
    {"id": "blk-door-cross-lab", "type": "figure", "level": "core", "fig_id": "door-cross-lab", "tool": "cross_product", "params": {"mode": "plain", "a": 2, "b": 3, "theta": 90, "names": {"a": "r", "b": "F", "c": "τ"}, "values": True}, "caption": r"The $2\ \mathrm m$ position vector and $3\ \mathrm N$ push. Slide only $\theta$; the readouts show $|\boldsymbol\tau|$ in N m and its direction.", "presets": DOOR_LAB_PRESETS, "cards": True, "concepts": ["cross-size", "cross-direction", "cross-zero"]},
    P("door-lab-readout", r"The result points up, perpendicular to the vector plane. For an anticlockwise push on a door drawn on the page, it points out of the page." , c=["cross-direction", "cross-zero"]),

    T("cross-door-table", ["Push angle", "Perpendicular part of 3 N", r"$|\mathbf r\times\mathbf F|$"], [
        [r"$0^\circ$", r"$3\sin0^\circ=0\ \mathrm N$", r"$2\times0=0\ \mathrm{N\,m}$"],
        [r"$30^\circ$", r"$3\times0.5=1.5\ \mathrm N$", r"$2\times1.5=3\ \mathrm{N\,m}$"],
        [r"$90^\circ$", r"$3\times1=3\ \mathrm N$", r"$2\times3=6\ \mathrm{N\,m}$"],
        [r"$180^\circ$", r"$3\sin180^\circ=0\ \mathrm N$", r"$2\times0=0\ \mathrm{N\,m}$"],
    ], title="One door, four push directions", quick="For fixed magnitudes the cross product is largest at 90° and zero for parallel vectors.", c=["cross-size", "cross-zero"]),

    P("cross-order-predict", r"Keep both arrows fixed. **Predict:** if the order changes from $\mathbf r\times\mathbf F$ to $\mathbf F\times\mathbf r$, does the result keep its size and direction? In the first {{phy11-06-extra-cross-product-order-a.plane|plane}}, the {{phy11-06-extra-cross-product-order-a.a|first vector $\mathbf a$}} is followed by the {{phy11-06-extra-cross-product-order-a.b|second vector $\mathbf b$}} through the smaller {{phy11-06-extra-cross-product-order-a.angle|angle}} to give {{phy11-06-extra-cross-product-order-a.c|the product}}. In the second {{phy11-06-extra-cross-product-order-b.plane|plane}}, start with {{phy11-06-extra-cross-product-order-b.b|$\mathbf b$}} and turn through the {{phy11-06-extra-cross-product-order-b.angle|same angle}} to {{phy11-06-extra-cross-product-order-b.a|$\mathbf a$}}; {{phy11-06-extra-cross-product-order-b.c|the product}} points in the opposite direction. Both products have size $ab\sin\theta$ and are perpendicular to the shared plane, but the hand turns in opposite senses. The scalar product is commutative, meaning its result stays the same when inputs switch: $\mathbf a\cdot\mathbf b=\mathbf b\cdot\mathbf a$. The vector product is anti-commutative: switching inputs changes the sign, $\mathbf a\times\mathbf b=-\mathbf b\times\mathbf a$. For parallel inputs, both products are zero." , c=["cross-order", "cross-commutation"]),
    CONTRAST("cross-order-contrast", "Same vectors, reversed order", {"tool": "panels", "fig_id": "phy11-06-extra-cross-product-order", "params": FIG_ORDER},
             [{"title": r"$\mathbf r\times\mathbf F$", "tone": "blue", "facts": [["order", r"first $\mathbf r$, then $\mathbf F$"], ["magnitude", r"$2\times3\times1=6\ \mathrm{N\,m}$"], ["direction", "out of the page"]]},
              {"title": r"$\mathbf F\times\mathbf r$", "tone": "green", "facts": [["order", r"first $\mathbf F$, then $\mathbf r$"], ["magnitude", r"$3\times2\times1=6\ \mathrm{N\,m}$"], ["direction", "into the page"]]}],
             "Reversing the order reverses the direction, not the size.", c=["cross-order"]),
    CARDS("cross-order-cards", "Same push, two orders", [
        {"title": r"$\mathbf r\times\mathbf F$", "tone": "blue", "latex": [r"|\mathbf r\times\mathbf F|", r"=2\times3\times\sin90^\circ", r"=6\ \mathrm{N\,m}"], "result": r"$6\ \mathrm{N\,m}$ out of page"},
        {"title": r"$\mathbf F\times\mathbf r$", "tone": "green", "latex": [r"|\mathbf F\times\mathbf r|", r"=3\times2\times\sin90^\circ", r"=6\ \mathrm{N\,m}"], "result": r"$6\ \mathrm{N\,m}$ into page"}],
          c=["cross-order"]),
    CORE(TRAP("cross-order-trap", r"A common mistake is to say that switching the order gives the same vector because both magnitudes are $6\ \mathrm{N\,m}$. The magnitudes match, but the directions oppose: $\mathbf F\times\mathbf r=-\mathbf r\times\mathbf F$.", r"Swap the inputs: reverse the cross product.", c=["cross-order"])),

    P("cross-reflection-distribution", r"Reverse all three coordinate directions together: $x\to-x$, $y\to-y$, $z\to-z$. This complete inversion sends $\mathbf a\to-\mathbf a$ and $\mathbf b\to-\mathbf b$. Two minus signs cancel, so $(-\mathbf a)\times(-\mathbf b)=\mathbf a\times\mathbf b$: the cross product does not change under complete inversion. For our door, $(-\mathbf r)\times(-\mathbf F)$ has magnitude $6\ \mathrm{N\,m}$ in the original result direction." , c=["cross-reflection"]),
    L("cross-distribution", [
        {"text": r"**Distributive** means multiply each term of a sum separately, keeping the order:", "sub": [r"Scalar product: $\mathbf a\cdot(\mathbf b+\mathbf c)=\mathbf a\cdot\mathbf b+\mathbf a\cdot\mathbf c$.", r"Vector product: $\mathbf a\times(\mathbf b+\mathbf c)=\mathbf a\times\mathbf b+\mathbf a\times\mathbf c$."]},
        {"text": r"For a 2 m position vector and two pushes of 1 N and 2 N across the door in the same direction, $r\times(F_1+F_2)=2\times3=6\ \mathrm{N\,m}$, while $r\times F_1+r\times F_2=2\times1+2\times2=6\ \mathrm{N\,m}$, in the same direction."},
    ], title="Both products distribute over addition", c=["cross-distribution"]),

    P("cross-unit-intro", r"A **unit vector** has magnitude one. $\hat{\mathbf i}$, $\hat{\mathbf j}$ and $\hat{\mathbf k}$ point along the mutually perpendicular positive $x$, $y$ and $z$ axes. A **null vector** has magnitude zero and no direction. Any vector crossed with itself is zero: $|\mathbf a\times\mathbf a|=a^2\sin0^\circ=0$, so $\mathbf a\times\mathbf a=\mathbf 0$." , c=["cross-unit-rules"]),
    T("cross-unit-table", ["Cross product", "Result"], [
        [r"$\hat{\mathbf i}\times\hat{\mathbf i}$", r"$\mathbf 0$"],
        [r"$\hat{\mathbf j}\times\hat{\mathbf j}$", r"$\mathbf 0$"],
        [r"$\hat{\mathbf k}\times\hat{\mathbf k}$", r"$\mathbf 0$"],
        [r"$\hat{\mathbf i}\times\hat{\mathbf j}$", r"$\hat{\mathbf k}$"],
        [r"$\hat{\mathbf j}\times\hat{\mathbf k}$", r"$\hat{\mathbf i}$"],
        [r"$\hat{\mathbf k}\times\hat{\mathbf i}$", r"$\hat{\mathbf j}$"],
        [r"$\hat{\mathbf j}\times\hat{\mathbf i}$", r"$-\hat{\mathbf k}$"],
        [r"$\hat{\mathbf k}\times\hat{\mathbf j}$", r"$-\hat{\mathbf i}$"],
        [r"$\hat{\mathbf i}\times\hat{\mathbf k}$", r"$-\hat{\mathbf j}$"],
    ], title="The unit-vector cross products", caption=r"For example, $|\hat{\mathbf i}\times\hat{\mathbf j}|=1\times1\times\sin90^\circ=1$; the right-hand rule points it along $+\hat{\mathbf k}$. Reading $\hat{\mathbf i}\to\hat{\mathbf j}\to\hat{\mathbf k}\to\hat{\mathbf i}$ forward gives positive results; reading backwards gives negative results.", quick="Same unit vectors give zero; forward cyclic order gives positive, reverse gives negative.", c=["cross-unit-rules"]),

    FX("cross-components-formula", "Cross product in components", r"\mathbf a\times\mathbf b=(a_yb_z-a_zb_y)\hat{\mathbf i}+(a_zb_x-a_xb_z)\hat{\mathbf j}+(a_xb_y-a_yb_x)\hat{\mathbf k}=\begin{vmatrix}\hat{\mathbf i}&\hat{\mathbf j}&\hat{\mathbf k}\\a_x&a_y&a_z\\b_x&b_y&b_z\end{vmatrix}", r"Distribute components and use cyclic unit-vector signs.",
       where=[(r"\mathbf a=a_x\hat{\mathbf i}+a_y\hat{\mathbf j}+a_z\hat{\mathbf k}", "first vector; each subscript is its signed component along that axis"),
              (r"\mathbf b=b_x\hat{\mathbf i}+b_y\hat{\mathbf j}+b_z\hat{\mathbf k}", "second vector; each subscript is its signed component along that axis"),
              (r"\hat{\mathbf i},\hat{\mathbf j},\hat{\mathbf k}", "unit vectors along the positive $x$, $y$, and $z$ axes")],
       note=r"The determinant is a compact three-row arrangement of the same calculation. Expand it as $\hat{\mathbf i}(a_yb_z-a_zb_y)-\hat{\mathbf j}(a_xb_z-a_zb_x)+\hat{\mathbf k}(a_xb_y-a_yb_x)$: the middle term has a minus sign.", c=["cross-components"]),
    DER("cross-components-derivation", "Why the component formula works", r"$\mathbf a=a_x\hat{\mathbf i}+a_y\hat{\mathbf j}+a_z\hat{\mathbf k},\quad\mathbf b=b_x\hat{\mathbf i}+b_y\hat{\mathbf j}+b_z\hat{\mathbf k}$", [
        (r"(a_x\hat{\mathbf i}+a_y\hat{\mathbf j}+a_z\hat{\mathbf k})\times(b_x\hat{\mathbf i}+b_y\hat{\mathbf j}+b_z\hat{\mathbf k})", "Substitute the component forms of the first and second vectors."),
        (r"a_xb_y\hat{\mathbf k}-a_xb_z\hat{\mathbf j}-a_yb_x\hat{\mathbf k}+a_yb_z\hat{\mathbf i}+a_zb_x\hat{\mathbf j}-a_zb_y\hat{\mathbf i}", "Distribute the product, use the unit-vector table, and drop the three same-axis zero products."),
        (r"(a_yb_z-a_zb_y)\hat{\mathbf i}+(a_zb_x-a_xb_z)\hat{\mathbf j}+(a_xb_y-a_yb_x)\hat{\mathbf k}", "Collect the coefficients of each direction."),
    ], r"\mathbf a\times\mathbf b=(a_yb_z-a_zb_y)\hat{\mathbf i}+(a_zb_x-a_xb_z)\hat{\mathbf j}+(a_xb_y-a_yb_x)\hat{\mathbf k}", "Distribute components and use cyclic unit-vector signs.", c=["cross-components"]),

    CORE(TIP("cross-solve-tip", r"**Which rule?** For an angle, use $ab\sin\theta$ and the right-hand rule. For components, put the first vector in the second determinant row and the second vector in the third; expand with the middle minus sign. Check that the result is perpendicular to both inputs, and check units if given. For the door, $\mathbf r=2\hat{\mathbf i}\ \mathrm m$ and $\mathbf F=3\hat{\mathbf j}\ \mathrm N$: $\mathbf r\times\mathbf F=2\times3(\hat{\mathbf i}\times\hat{\mathbf j})=6\hat{\mathbf k}\ \mathrm{N\,m}$, out of the page. Reversing them gives $\mathbf F\times\mathbf r=3\times2(\hat{\mathbf j}\times\hat{\mathbf i})=-6\hat{\mathbf k}\ \mathrm{N\,m}$. Check: $(6\hat{\mathbf k})\cdot(2\hat{\mathbf i})=0$ and $(6\hat{\mathbf k})\cdot(3\hat{\mathbf j})=0$.")),
    CORE(TRAP("cross-middle-trap", r"A common sign error is to write the middle determinant term as $+(a_xb_z-a_zb_x)\hat{\mathbf j}$. The middle determinant term carries a minus sign: $-(a_xb_z-a_zb_x)\hat{\mathbf j}=(a_zb_x-a_xb_z)\hat{\mathbf j}$.", "The determinant's middle term carries a minus sign.", c=["cross-components"])),

    SEE(EX("cross-example-64", r"(Example 6.4) Find the scalar and vector products of $\mathbf a=3\hat{\mathbf i}-4\hat{\mathbf j}+5\hat{\mathbf k}$ and $\mathbf b=-2\hat{\mathbf i}+\hat{\mathbf j}+3\hat{\mathbf k}$.", [
        r"**Which rule?** Use the sum of products of matching components for the scalar product and the determinant for the vector product.",
        r"Scalar product: $\mathbf a\cdot\mathbf b=3(-2)+(-4)(1)+5(3)=-6-4+15=5$.",
        r"For $\mathbf a\times\mathbf b$, put rows $(\hat{\mathbf i},\hat{\mathbf j},\hat{\mathbf k})$, $(3,-4,5)$, and $(-2,1,3)$ in the determinant.",
        r"$\hat{\mathbf i}$ coefficient: $(-4)(3)-5(1)=-12-5=-17$.",
        r"$\hat{\mathbf j}$ coefficient: $-[3(3)-5(-2)]=-[9+10]=-19$.",
        r"$\hat{\mathbf k}$ coefficient: $3(1)-(-4)(-2)=3-8=-5$.",
        r"Thus $\mathbf a\times\mathbf b=-17\hat{\mathbf i}-19\hat{\mathbf j}-5\hat{\mathbf k}$ and $\mathbf b\times\mathbf a=17\hat{\mathbf i}+19\hat{\mathbf j}+5\hat{\mathbf k}$.",
        r"Check: $\mathbf a\cdot(\mathbf a\times\mathbf b)=3(-17)+(-4)(-19)+5(-5)=-51+76-25=0$. Also $\mathbf b\cdot(\mathbf a\times\mathbf b)=(-2)(-17)+1(-19)+3(-5)=34-19-15=0$. The result is perpendicular to both inputs.",
        r"If the last component is $-3$ instead, let $\mathbf b'=-2\hat{\mathbf i}+\hat{\mathbf j}-3\hat{\mathbf k}$. Then $\mathbf a\cdot\mathbf b'=3(-2)+(-4)(1)+5(-3)=-6-4-15=-25$.",
        r"For this changed input, $\mathbf a\times\mathbf b'=[(-4)(-3)-5(1)]\hat{\mathbf i}-[3(-3)-5(-2)]\hat{\mathbf j}+[3(1)-(-4)(-2)]\hat{\mathbf k}=7\hat{\mathbf i}-\hat{\mathbf j}-5\hat{\mathbf k}$, and $\mathbf b'\times\mathbf a=-7\hat{\mathbf i}+\hat{\mathbf j}+5\hat{\mathbf k}$.",
        r"Check the changed input: $\mathbf a\cdot(\mathbf a\times\mathbf b')=21+4-25=0$ and $\mathbf b'\cdot(\mathbf a\times\mathbf b')=-14-1+15=0$."
    ], c=["cross-example", "cross-components", "cross-order"]), {"type": "spot_mistake", "label": "Spot the middle sign", "data": {
        "title": "One line is wrong",
        "problem": r"$\mathbf a=3\hat{\mathbf i}-4\hat{\mathbf j}+5\hat{\mathbf k}$, $\mathbf b=-2\hat{\mathbf i}+\hat{\mathbf j}+3\hat{\mathbf k}$. Find $\mathbf a\times\mathbf b$.",
        "lines": [r"$\hat{\mathbf i}$ coefficient $=(-4)(3)-5(1)=-17$", r"$\hat{\mathbf j}$ coefficient $=3(3)-5(-2)=+19$", r"$\hat{\mathbf k}$ coefficient $=3(1)-(-4)(-2)=-5$", r"$\mathbf a\times\mathbf b=-17\hat{\mathbf i}+19\hat{\mathbf j}-5\hat{\mathbf k}$"],
        "wrong": 1,
        "why": "The middle determinant term has a minus sign outside the bracket.",
        "fix": r"$-[9+10]=-19$, so $\mathbf a\times\mathbf b=-17\hat{\mathbf i}-19\hat{\mathbf j}-5\hat{\mathbf k}$."
    }}),

    CHK("cross-check", [
        (r"A vector of magnitude $2$ points right and one of magnitude $3$ points up in the page. What is the first crossed with the second?", [r"$6$ into the page", r"$6$ out of the page", r"$5$ out of the page", r"$6$ to the right"], 1, r"$2\times3\times\sin90^\circ=6$, and curling the right hand from right to up points out of the page. B reverses the order; C adds the magnitudes; D puts the result in the input plane."),
        (r"If $\mathbf u=\hat{\mathbf i}+\hat{\mathbf j}$ and $\mathbf v=\hat{\mathbf j}$, what is $\mathbf v\times\mathbf u$?", [r"$\hat{\mathbf k}$", r"$\hat{\mathbf j}$", r"$\mathbf 0$", r"$-\hat{\mathbf k}$"], 3, r"$\hat{\mathbf j}\times(\hat{\mathbf i}+\hat{\mathbf j})=-\hat{\mathbf k}+\mathbf 0=-\hat{\mathbf k}$. A reverses the order; B mistakes the answer for an input; C incorrectly cancels the perpendicular terms."),
    ], explain=(r"How do you find both the size and direction of a cross product, and what changes if you swap its inputs?", [r"Use $ab\sin\theta$ with the angle between the vectors.", r"The result is perpendicular to their plane.", r"Curl the right-hand fingers from the first vector to the second through the smaller angle; the thumb points along the result.", r"Swapping inputs keeps the size and reverses the direction.", r"Parallel vectors give zero, with no direction."]), c=["cross-size", "cross-direction", "cross-order"]),
]

concepts = {
    "cross-definition": con("cross-definition", "Vector product", r"$\mathbf c=\mathbf a\times\mathbf b$ is perpendicular to the plane and follows the right-hand rule."),
    "cross-size": con("cross-size", "Magnitude of a cross product", r"$|\mathbf a\times\mathbf b|=ab\sin\theta$; only the perpendicular part contributes."),
    "cross-order": con("cross-order-contrast", "Order of a cross product", r"Reversing the inputs keeps the magnitude and reverses the direction."),
    "cross-direction": con("cross-screw-picture", "Right-hand direction", "Curl from the first vector to the second through the smaller angle."),
    "cross-zero": con("cross-door-table", "Zero cross product", "Parallel vectors give zero magnitude and no direction."),
    "cross-commutation": con("cross-order-contrast", "Commutative and anti-commutative", r"The scalar product commutes; the cross product changes sign when inputs swap."),
    "cross-reflection": con("cross-reflection-distribution", "Reflection of a cross product", r"Reversing all three coordinates sends $(-\mathbf a)\times(-\mathbf b)$ back to $\mathbf a\times\mathbf b$."),
    "cross-distribution": con("cross-distribution", "Distributive property", "Apply the product to each term of a sum, keeping the vector order."),
    "cross-unit-rules": con("cross-unit-table", "Unit-vector products", "Forward cyclic products are positive; reversing their order makes them negative."),
    "cross-components": con("cross-components-formula", "Component form", "Distribute the components and use the unit-vector cross products."),
    "cross-example": con("cross-example-64", "Scalar and vector products", "Use matching components for the dot product and a determinant for the cross product."),
}

RECAP = [
    r"$\mathbf c=\mathbf a\times\mathbf b$ is perpendicular to the input plane; its direction follows the right-hand rule.",
    r"$|\mathbf a\times\mathbf b|=ab\sin\theta$: zero for parallel vectors and largest at $90^\circ$ for fixed magnitudes.",
    r"$\mathbf a\times\mathbf b=-\mathbf b\times\mathbf a$; scalar products commute, vector products do not.",
    r"$\mathbf a\times\mathbf a=\mathbf 0$; forward cyclic unit-vector products are positive, reversed products negative.",
    r"Distribute over components to get $(a_yb_z-a_zb_y)\hat{\mathbf i}+(a_zb_x-a_xb_z)\hat{\mathbf j}+(a_xb_y-a_yb_x)\hat{\mathbf k}$.",
    r"For $\mathbf a=3\hat{\mathbf i}-4\hat{\mathbf j}+5\hat{\mathbf k}$ and $\mathbf b=-2\hat{\mathbf i}+\hat{\mathbf j}+3\hat{\mathbf k}$: $\mathbf a\cdot\mathbf b=5$, $\mathbf a\times\mathbf b=-17\hat{\mathbf i}-19\hat{\mathbf j}-5\hat{\mathbf k}$.",
]

NOTE = note("6.5", TOPIC_ID, "Vector product of two vectors", [sub(SUB_KEY, SUB_ID, SUB_NAME, blocks)], concepts, RECAP)
NOTE["author"] = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
