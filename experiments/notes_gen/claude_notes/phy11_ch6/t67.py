"""6.7 Torque and angular momentum: the hand-written gold standard of spec v3 ("teacher").

Order (teaching order; the book's own order too, which the database subtopic list scrambles):
  torque -> angular momentum of a particle -> dl/dt = tau -> system of particles -> conservation.
Each idea: everyday picture first, then the exam definition, the formula with every symbol, when it is zero,
why it is so, the trap, how to solve, and a check that tests understanding (not recall).
"""
from build import *
from build import _opt

TOPIC = {"id": "60ed1531-3390-4ce2-a3e3-84834bfe2d7a", "number": "6.7", "name": "Torque and angular momentum"}
SUB = {
    "torque": ("6-7-1-moment-of-force-torque", "4e4bc517-2fe0-4f97-a567-2cd3875e8491", "6.7.1 Moment of force (Torque)"),
    "particle": ("angular-momentum-of-a-particle", "687c2ccc-7c97-45b4-9181-96bc7c2bb8fc", "Angular momentum of a particle"),
    "relation": ("relation-between-torque-and-angular-mome", "d2687620-2427-4df5-bfe1-ef9c9aac81cc", "Relation between torque and angular momentum"),
    "system": ("6-7-2-angular-momentum-of-a-particle-and", "9f31272f-9d4c-4b59-a06b-d36457ac2a7d",
               "6.7.2 Angular momentum of a particle and system of particles"),
    "conservation": ("conservation-of-angular-momentum", "a7959865-ed22-484f-805f-0e7183ed615a", "Conservation of angular momentum"),
}


def CORE(b):
    """Traps and tips the average student must not miss are shown open, not behind a chip."""
    b["level"] = "core"
    return b


def SEE(b, *items):
    """Attach the notes' existing explainer tools (explainer-catalog.js) under a block as "See it" chips."""
    b["see"] = list(items)
    return b


FADED_SPANNER = {"type": "faded", "label": "Your turn: a slanting push", "data": {
    "title": "A 0.4 m spanner, a 50 N push at 60° to the handle",
    "problem": r"A force of 50 N is applied at the end of a spanner 0.4 m long, at $60^\circ$ to the handle. Find the torque about the nut.",
    "steps": [
        {"show": r"$r=0.4\ \mathrm m$, $F=50\ \mathrm N$, $\theta=60^\circ$", "say": "Origin at the nut; the angle is between the handle (along r) and the force."},
        {"show": r"$\tau=rF\sin\theta$", "say": "Only the part of the force across the handle turns the nut.",
         "ask": {"prompt": "Which expression gives the torque?", "choices": [r"$rF\sin\theta$", r"$rF\cos\theta$", r"$rF$", r"$F/r$"], "answer": 0,
                 "why": ["", r"$\cos\theta$ would be the part along the handle, which does not turn the nut.", "That is only right at 90°.", "Torque grows with r; it is not F divided by r."]}},
        {"show": r"$\tau=0.4\times50\times\sin60^\circ=20\times0.866\approx17.3\ \mathrm{N\,m}$", "say": "Put the numbers in.",
         "ask": {"prompt": "The torque is about:", "choices": [r"$17.3\ \mathrm{N\,m}$", r"$10\ \mathrm{N\,m}$", r"$20\ \mathrm{N\,m}$", r"$125\ \mathrm{N\,m}$"], "answer": 0,
                 "why": ["", r"That uses $\cos60^\circ=0.5$.", r"That forgets $\sin\theta$.", "That divides F by r."]}},
    ],
    "result": r"$\tau\approx17.3\ \mathrm{N\,m}$"}}

SPOT_J = {"type": "spot_mistake", "label": "Spot the mistake: the j sign", "data": {
    "title": "One line is wrong",
    "problem": r"Find $\boldsymbol\tau=\mathbf r\times\mathbf F$ for $\mathbf r=\hat{\mathbf i}-\hat{\mathbf j}+\hat{\mathbf k}$, $\mathbf F=7\hat{\mathbf i}+3\hat{\mathbf j}-5\hat{\mathbf k}$.",
    "lines": [r"Rows: $(1,-1,1)$ for $\mathbf r$, then $(7,3,-5)$ for $\mathbf F$.",
              r"$\hat{\mathbf i}$: $(-1)(-5)-(1)(3)=2$",
              r"$\hat{\mathbf j}$: $(1)(-5)-(1)(7)=-12$",
              r"$\hat{\mathbf k}$: $(1)(3)-(-1)(7)=10$",
              r"$\boldsymbol\tau=2\hat{\mathbf i}-12\hat{\mathbf j}+10\hat{\mathbf k}$"],
    "wrong": 2,
    "why": r"The $\hat{\mathbf j}$ term of a determinant carries a minus sign in front: $-[(1)(-5)-(1)(7)]$.",
    "fix": r"$\hat{\mathbf j}$: $-(-5-7)=+12$, so $\boldsymbol\tau=2\hat{\mathbf i}+12\hat{\mathbf j}+10\hat{\mathbf k}$. Check: $\boldsymbol\tau\cdot\mathbf r=0$ only with $+12$."}}

FADED_LINE = {"type": "faded", "label": "Your turn: angular momentum of a moving ball", "data": {
    "title": "A 0.5 kg ball at 4 m/s along the line y = 3 m",
    "problem": r"A 0.5 kg ball moves at 4 m/s parallel to the $x$-axis along the line $y=3\ \mathrm m$. Find its angular momentum about the origin, and about the point $(0, 3\ \mathrm m)$.",
    "steps": [
        {"show": r"$p=mv=0.5\times4=2\ \mathrm{kg\,m\,s^{-1}}$", "say": "First the momentum."},
        {"show": r"$r_\perp=3\ \mathrm m$", "say": "The perpendicular distance from the origin to the line y = 3 m.",
         "ask": {"prompt": r"Which distance goes into $l=r_\perp p$?", "choices": ["3 m, from O to the line", "the distance from O to the ball", "zero, it moves in a straight line"], "answer": 0,
                 "why": ["", "That distance changes as the ball moves; the perpendicular distance does not.", "Only points on the line give zero."]}},
        {"show": r"$l=3\times2=6\ \mathrm{kg\,m^2\,s^{-1}}$ about O; $0$ about $(0,3)$", "say": "The point (0, 3) lies on the line of motion.",
         "ask": {"prompt": "About the point (0, 3 m) the angular momentum is:", "choices": ["zero", r"$6\ \mathrm{kg\,m^2\,s^{-1}}$", r"$12\ \mathrm{kg\,m^2\,s^{-1}}$"], "answer": 0,
                 "why": ["", "That is about the origin, 3 m from the line.", "The distance to the line is not 6 m."]}},
    ],
    "result": r"$6\ \mathrm{kg\,m^2\,s^{-1}}$ about O, zero about $(0,3\ \mathrm m)$"}}


# The story of the torque lesson: one door, 0.8 m wide, one push of 20 N. Every picture, number and card uses it.
DOOR_L, PUSH = 0.8, 20
door = lambda **k: dict({"L": DOOR_L, "r": DOOR_L, "F": PUSH, "theta": 90}, **k)
LAB_PRESETS = [{"label": "Edge, at 90°", "values": {"r": 0.8, "theta": 90}}, {"label": "Middle, at 90°", "values": {"r": 0.4, "theta": 90}},
               {"label": "Edge, slanting 30°", "values": {"r": 0.8, "theta": 30}}, {"label": "Towards the hinge", "values": {"r": 0.8, "theta": 180}},
               {"label": "At the hinge", "values": {"r": 0, "theta": 90}}]


def CONTRAST(i, title, figure, sides, verdict, c=None, caption=None):
    """Presentation: one shared scene, two cases side by side under it (coloured title + facts), the verdict."""
    b = {"id": i, "type": "contrast", "level": "core", "title": title, "figure": figure, "sides": sides, "verdict": verdict}
    if caption:
        b["caption"] = caption
    return _opt(b, None, c)


def CARDS(i, title, cards, caption=None, c=None):
    """Presentation: twin formula cards, each with the story's numbers put in and the answer large in its colour."""
    b = {"id": i, "type": "cards", "level": "core", "title": title, "cards": cards}
    if caption:
        b["caption"] = caption
    return _opt(b, None, c)


INTRO = [
    P("in-p1", r"Up to now a force did one job: it changed how fast a body **moves along**. But a door, a wheel or a spanner does not "
               r"move along; it **turns**. This topic builds the two quantities that describe turning, and both are made the same way, "
               r"as a **vector product** with the position vector $\mathbf r$:"),
    T("in-t1", ["Moving along (linear)", "Turning (rotational)", "Made as"], [
        ["Force $\\mathbf F$", "Torque $\\boldsymbol\\tau$", "$\\boldsymbol\\tau=\\mathbf r\\times\\mathbf F$"],
        ["Linear momentum $\\mathbf p$", "Angular momentum $\\boldsymbol{l}$", "$\\boldsymbol{l}=\\mathbf r\\times\\mathbf p$"],
        ["$\\mathbf F=\\dfrac{d\\mathbf p}{dt}$", "$\\boldsymbol\\tau=\\dfrac{d\\boldsymbol{l}}{dt}$", "the same law, for turning"],
    ], title="The map of this topic", quick=r"Torque $=\mathbf r\times\mathbf F$, angular momentum $=\mathbf r\times\mathbf p$, and $\boldsymbol\tau=d\boldsymbol{l}/dt$ (like $\mathbf F=d\mathbf p/dt$)."),
    P("in-p2", r"Keep this table in mind: every rule of linear motion you already know has a turning twin. This is especially important "
               r"for systems of particles and **rigid bodies**, the subject of the rest of the chapter."),
]

# ============================================================== 1. Torque
torque = [
    P("tq-p1", r"**Start with a door.** It turns only about the vertical line through its hinges. Take a door **0.8 m** wide and push "
               r"it with the **same 20 N** each time. **Predict first:** does it matter where you push?"),
    CONTRAST("tq-ct1", "Same push, two places",
             {"tool": "panels", "fig_id": "door-two", "params": {"columns": 1, "letters": False, "panels": [
                 {"tool": "door_torque", "params": door(graph=False, split=False, arm=False), "caption": "Push A: at the edge"},
                 {"tool": "door_torque", "params": door(r=0.4, graph=False, split=False, arm=False), "caption": "Push B: at the middle"}]}},
             [{"title": "Push A: edge", "tone": "blue", "facts": [["distance from hinge", r"$r=0.8\ \mathrm m$"], ["push", r"$20\ \mathrm N$, at $90^\circ$"],
                                                                 ["turning effect", r"$\tau=16\ \mathrm{N\,m}$"]]},
              {"title": "Push B: middle", "tone": "green", "facts": [["distance from hinge", r"$r=0.4\ \mathrm m$"], ["push", r"$20\ \mathrm N$, at $90^\circ$"],
                                                                    ["turning effect", r"$\tau=8\ \mathrm{N\,m}$"]]}],
             r"Same force, half the distance, half the turning. For turning, **where** you push matters, not only how hard.",
             c=["torque-idea"]),
    P("tq-p2", r"And **how** you push matters too: the same 20 N at the edge but pointing **towards the hinge** does not turn the door at "
               r"all, and a push **at the hinge** does nothing however hard it is. That is why a door handle is fixed at the edge, far from "
               r"the hinges, and why a long spanner loosens a nut that a short one cannot. The turning effect of a force has its own name.",
      c=["torque-idea"]),
    D("tq-d1", "Moment of force (torque)", r"The rotational analogue of force. If a force $\mathbf F$ acts on a particle at a point P whose "
               r"position vector from the origin O is $\mathbf r$, the moment of the force about O is the vector product "
               r"$\boldsymbol\tau=\mathbf r\times\mathbf F$. It is also called **torque** or **couple**.",
      latex=r"\boldsymbol\tau=\mathbf r\times\mathbf F", quick=r"Torque about O: $\boldsymbol\tau=\mathbf r\times\mathbf F$ ($\mathbf r$ from O to where $\mathbf F$ acts).",
      c=["torque-def"]),
    P("tq-p3", r"{{phy11-06-fig-6-18.a|The position vector $\mathbf r$}} runs from O to the point P where "
               r"{{phy11-06-fig-6-18.b|the force $\mathbf F$}} acts, and the two make {{phy11-06-fig-6-18.angle|an angle $\theta$}}. "
               r"{{phy11-06-fig-6-18.c|The torque $\boldsymbol\tau$}} comes out **perpendicular to the plane** that holds $\mathbf r$ "
               r"and $\mathbf F$ (the plane of the {{phy11-06-fig-6-18.axes|$x$- and $y$-axes}}). Its direction is given by the **right-handed screw rule**: "
               r"turn a screw from $\mathbf r$ towards $\mathbf F$; the way it moves is the way $\boldsymbol\tau$ points.", c=["torque-def"]),
    F("phy11-06-fig-6-18", "cross_product", {"mode": "torque"},
      r"Fig. 6.18: the torque of a force. Press Play to build it: $\mathbf r$, then $\mathbf F$, the angle $\theta$, the dashed perpendicular "
      r"from O to the line of $\mathbf F$, and finally $\boldsymbol\tau$ standing up out of their plane.", c=["torque-def", "torque-size"]),
    FX("tq-f1", "Size of the torque", r"\tau=rF\sin\theta=r_\perp F=rF_\perp",
       r"$\tau=rF\sin\theta=r_\perp F=rF_\perp$",
       where=[(r"r", "distance OP, from the origin to the point where the force acts"), (r"F", "size of the force"),
              (r"\theta", r"angle between $\mathbf r$ and $\mathbf F$ (tail to tail)"),
              (r"r_\perp=r\sin\theta", "perpendicular distance from O to the line of action of the force (the moment arm)"),
              (r"F_\perp=F\sin\theta", r"part of the force at right angles to $\mathbf r$")],
       note=r"SI unit newton metre (N m); dimensions $[\mathrm{ML^2T^{-2}}]$.", c=["torque-size"]),
    P("tq-p4", r"**Experiment: where does $\sin\theta$ come from?** Back to our door. Tap the cases, or slide $r$, $\theta$ and $F$, and "
               r"watch the push split in two. {{door-lab.along|The part along the door}}, $F\cos\theta$, only pulls on the hinge; "
               r"it turns nothing. Only {{door-lab.across|the part across the door}}, $F\sin\theta$, turns it. That is the $\sin\theta$. "
               r"The same number comes another way: extend {{door-lab.line|the line of the push}} and measure "
               r"{{door-lab.rperp|$r_\perp$, the hinge's perpendicular distance from it}}. {{door-lab.graph|The small graph}} shows "
               r"$\tau$ for every angle: zero along the door, largest at $90^\circ$.", c=["torque-size"]),
    {"id": "blk-door-lab", "type": "figure", "level": "core", "fig_id": "door-lab", "tool": "door_torque", "params": door(),
     "caption": r"The 0.8 m door, a 20 N push. Tap a case, then slide. The big numbers are the answer for the push you set.",
     "presets": LAB_PRESETS, "cards": True, "concepts": ["torque-size", "torque-zero"]},
    CARDS("tq-cards", r"Two ways to the same answer (the slanting push, $\theta=30^\circ$)", [
        {"title": r"Use the part of the force: $\tau=rF_\perp$", "tone": "blue",
         "latex": [r"\tau=r\,(F\sin\theta)", r"=0.8\times(20\times0.5)", r"=0.8\times10"], "result": r"$8\ \mathrm{N\,m}$"},
        {"title": r"Use the moment arm: $\tau=r_\perp F$", "tone": "green",
         "latex": [r"\tau=(r\sin\theta)\,F", r"=(0.8\times0.5)\times20", r"=0.4\times20"], "result": r"$8\ \mathrm{N\,m}$"}],
          caption=r"Pick whichever is easier in the question: the part of the force across $\mathbf r$, or the perpendicular distance of the force's line.",
          c=["torque-size"]),
    T("tq-t1", ["The 20 N push on the 0.8 m door", "In the formula", "Torque"], [
        ["At the hinge", "$r=0$", "$0$"],
        ["At the edge, towards the hinge", "$\\theta=180^\\circ$: line of action through the hinge", "$0$"],
        ["At the edge, slanting $30^\\circ$", "$\\sin30^\\circ=0.5$", "$8\\ \\mathrm{N\\,m}$"],
        ["At the middle, at $90^\\circ$", "$r=0.4\\ \\mathrm m$", "$8\\ \\mathrm{N\\,m}$"],
        ["At the edge, at $90^\\circ$", "$r$ largest, $\\sin\\theta=1$", "$16\\ \\mathrm{N\\,m}$ (the most)"],
    ], title="Every case of the story in one table", quick=r"$\tau=0$ when $r=0$, $F=0$, or the line of the force passes through O ($\theta=0^\circ$ or $180^\circ$).",
      c=["torque-zero"]),
    P("tq-p5", r"So a force can be large and still give **no torque**: it only has to point along a line that passes through the origin. "
               r"Two more rules come straight from the vector product: if $\mathbf F$ is reversed, $\boldsymbol\tau$ is reversed; if both "
               r"$\mathbf r$ and $\mathbf F$ are reversed, $\boldsymbol\tau$ stays the same.", c=["torque-zero", "torque-direction"]),
    P("tq-p6", r"**Direction in a flat (2D) problem.** When $\mathbf r$ and $\mathbf F$ lie in the page, $\boldsymbol\tau$ is perpendicular to "
               r"the page. A force that turns the body **anticlockwise** gives a torque **out of** the page; **clockwise** gives a torque "
               r"**into** the page. That is all the right-hand rule says in such problems.", c=["torque-direction"]),
    CORE(TRAP("tq-tr1", r"**$r_\perp$ is not the distance to the point where the force acts.** It is the perpendicular distance from O to "
                        r"the **line** of the force. A 10 N force acts at P, 2 m from O, at $30^\circ$ to OP: $\tau=2\times10\times\sin30^\circ"
                        r"=10\ \mathrm{N\,m}$, not $20\ \mathrm{N\,m}$.",
              r"$r_\perp$ = perpendicular distance from O to the line of the force, not OP.", c=["torque-size"])),
    CORE(TRAP("tq-tr2", r"**Torque is always about a point.** The same force has different torques about different points (zero about any "
                        r"point on its own line). Never write a torque without saying **about which point**, and keep the same point "
                        r"throughout one problem.", "A torque has no meaning without its origin; change O and τ changes.", c=["torque-def"])),
    TRAP("tq-tr3", r"**Order matters:** $\mathbf F\times\mathbf r=-\,\mathbf r\times\mathbf F$. Writing the force first flips the sign of every "
                   r"component of your answer.", r"$\boldsymbol\tau=\mathbf r\times\mathbf F$, never $\mathbf F\times\mathbf r$.", c=["torque-direction"]),
    TRAP("tq-tr4", r"Torque and work have the **same dimensions** $[\mathrm{ML^2T^{-2}}]$, but they are different quantities: torque is a "
                   r"**vector**, work a **scalar**. Write torque in N m, never in joules.", "Torque: vector, N m. Work: scalar, J. Same dimensions.",
         c=["torque-size"]),
    SEE(EX("tq-ex1", r"A spanner 0.25 m long is pushed at its end with a force of 40 N. Find the torque about the nut when the push is "
                 r"(a) at right angles to the spanner, (b) at $30^\circ$ to the spanner.",
       [r"**Which rule?** Torque about the nut, $\tau=rF\sin\theta$; $\theta$ is the angle between the spanner (along $\mathbf r$) and the push.",
        r"Origin: the centre of the nut. $r=0.25\ \mathrm m$ (nut to the point of push), $F=40\ \mathrm N$.",
        r"(a) $\theta=90^\circ$: $\tau=rF\sin90^\circ=0.25\times40\times1=10\ \mathrm{N\,m}$.",
        r"(b) $\theta=30^\circ$: $\tau=0.25\times40\times\sin30^\circ=0.25\times40\times0.5=5\ \mathrm{N\,m}$.",
        r"Same force, half the torque: a slanting push wastes the part of the force that lies along the spanner."], c=["torque-size"]), FADED_SPANNER),
    SEE(EX("tq-ex2", r"(Example 6.5) Find the torque of a force $7\hat{\mathbf i}+3\hat{\mathbf j}-5\hat{\mathbf k}$ about the origin. The force "
                 r"acts on a particle whose position vector is $\hat{\mathbf i}-\hat{\mathbf j}+\hat{\mathbf k}$.",
       [r"**Which rule?** Both vectors are given in components, so use $\boldsymbol\tau=\mathbf r\times\mathbf F$ by the determinant.",
        r"Write the two vectors: $\mathbf r=\hat{\mathbf i}-\hat{\mathbf j}+\hat{\mathbf k}$ and $\mathbf F=7\hat{\mathbf i}+3\hat{\mathbf j}-5\hat{\mathbf k}$.",
        r"Use the determinant rule for $\boldsymbol\tau=\mathbf r\times\mathbf F$: row 1 $\hat{\mathbf i},\hat{\mathbf j},\hat{\mathbf k}$; "
        r"row 2 the components of $\mathbf r$ $(1,-1,1)$; row 3 the components of $\mathbf F$ $(7,3,-5)$. $\mathbf r$ goes **before** $\mathbf F$.",
        r"$\hat{\mathbf i}$: $(-1)(-5)-(1)(3)=5-3=2$.",
        r"$\hat{\mathbf j}$ (remember the minus sign): $-[(1)(-5)-(1)(7)]=-(-5-7)=12$.",
        r"$\hat{\mathbf k}$: $(1)(3)-(-1)(7)=3+7=10$.",
        r"So $\boldsymbol\tau=2\hat{\mathbf i}+12\hat{\mathbf j}+10\hat{\mathbf k}$ (in N m when $\mathbf r$ is in m and $\mathbf F$ in N).",
        r"Check: $\boldsymbol\tau$ must be perpendicular to both. $\boldsymbol\tau\cdot\mathbf r=2-12+10=0$ and "
        r"$\boldsymbol\tau\cdot\mathbf F=14+36-50=0$. Both zero, so the answer is right."], c=["torque-def", "torque-direction"]), SPOT_J),
    CORE(TIP("tq-tip1", r"**How to solve a torque question.** (1) Fix the origin (the point or axis asked about). (2) Two numbers and an "
                        r"angle given: $\tau=rF\sin\theta$, or draw the line of the force and use $r_\perp F$. (3) Vectors in "
                        r"$\hat{\mathbf i},\hat{\mathbf j},\hat{\mathbf k}$ given: determinant with $\mathbf r$ in row 2, $\mathbf F$ in "
                        r"row 3. (4) Check: the line of the force through O means zero; a vector answer must be perpendicular to both "
                        r"$\mathbf r$ and $\mathbf F$.")),
    CORE(TIP("tq-tip2", r"**How it is asked.** (a) $\boldsymbol\tau$ of a force given in $\hat{\mathbf i},\hat{\mathbf j},\hat{\mathbf k}$ about the origin "
                        r"or about another point (then use $\mathbf r-\mathbf r_0$); (b) a force on a rod or door at an angle: find $\tau$; "
                        r"(c) statements: when is $\tau=0$, is torque a vector, its unit and dimensions.")),
    CHK("tq-chk", [
        (r"A force $\mathbf F=5\hat{\mathbf j}$ N acts at the point $(3\ \mathrm m,0,0)$. Its torque about the origin, and about the point $(3\ \mathrm m,4\ \mathrm m,0)$, are:",
         [r"$15\hat{\mathbf k}$ N m and zero", r"$15\hat{\mathbf k}$ N m both times", r"zero and $15\hat{\mathbf k}$ N m", r"$-15\hat{\mathbf k}$ N m and zero"], 0,
         r"About O: $\mathbf r=3\hat{\mathbf i}$, $3\hat{\mathbf i}\times5\hat{\mathbf j}=15\hat{\mathbf k}$. The point $(3,4,0)$ lies on the line of the force (the line $x=3$), so there the torque is zero."),
        ("You cannot loosen a nut with a spanner. Without pushing harder, which change helps most?",
         ["push at the end of the handle, at right angles to it", "push nearer the nut", "push along the handle towards the nut",
          "push at the end, at a small angle to the handle"], 0,
         r"Torque $=r_\perp F$: the largest $r$ with $\sin\theta=1$ gives the most torque for the same force."),
    ], explain=("A strong force on a door produces no rotation at all. Give two different reasons this can happen.",
                ["it acts at the hinge line (r = 0)", r"its line of action passes through the hinge ($\theta=0^\circ$ or $180^\circ$)",
                 "only the part of the force across r turns the door"]), c=["torque-size", "torque-zero"]),
]

# ============================================================== 2. Angular momentum of a particle
particle = [
    P("am-p1", r"Torque is the turning twin of force. The turning twin of **momentum** is **angular momentum**: a measure of how much "
               r"**turning motion** a particle has about a point. It is made exactly like torque, with $\mathbf p$ in place of "
               r"$\mathbf F$, so it is also called the **moment of (linear) momentum**.", c=["am-def"]),
    D("am-d1", "Angular momentum of a particle", r"For a particle of mass $m$ and linear momentum $\mathbf p=m\mathbf v$ at position "
               r"$\mathbf r$ from the origin O, the angular momentum about O is $\boldsymbol{l}=\mathbf r\times\mathbf p$.",
      latex=r"\boldsymbol{l}=\mathbf r\times\mathbf p", quick=r"$\boldsymbol{l}=\mathbf r\times\mathbf p$, about a chosen origin O.", c=["am-def"]),
    FX("am-f1", "Size of the angular momentum", r"l=rp\sin\theta=r_\perp p=rp_\perp", r"$l=rp\sin\theta=r_\perp p=rp_\perp$",
       where=[(r"\theta", r"angle between $\mathbf r$ and $\mathbf p$"),
              (r"r_\perp=r\sin\theta", r"perpendicular distance from O to the line along which $\mathbf p$ points"),
              (r"p_\perp=p\sin\theta", r"part of the momentum at right angles to $\mathbf r$")],
       note=r"Direction: perpendicular to the plane of $\mathbf r$ and $\mathbf p$, by the right-handed screw rule. Unit $\mathrm{kg\,m^2\,s^{-1}}$.",
       c=["am-size"]),
    L("am-l1", [r"the particle is at rest: $p=0$;", r"it is at the origin: $r=0$;",
                r"it moves along a line through the origin: $\theta=0^\circ$ or $180^\circ$."],
      title=r"Read it like torque: $l=0$ when", quick=r"$l=0$ if $p=0$, $r=0$, or the particle moves along a line through O.", c=["am-size"]),
    P("am-p2", r"A particle heading straight at O, or straight away from it, is not going **round** O at all, so it has no angular momentum about O. The most common exam case is the opposite one: a particle going round a circle of radius $r$ "
               r"with speed $v$, about the centre. There $\mathbf r\perp\mathbf v$, so $l=mvr$.", c=["am-size"]),
    CONTRAST("am-ct1", "Same ball, two paths",
             {"tool": "paths_about_point", "fig_id": "ball-two", "params": {"m": 2, "v": 3, "paths": [
                 {"d": 0, "label": "A", "color": "blue"}, {"d": 4, "label": "B", "color": "green"}]}},
             [{"title": "Ball A", "tone": "blue", "facts": [["momentum", r"$p=2\times3=6\ \mathrm{kg\,m\,s^{-1}}$"], ["distance of its line from O", r"$r_\perp=0$"],
                                                           ["angular momentum", r"$l=0$"]]},
              {"title": "Ball B", "tone": "green", "facts": [["momentum", r"$p=6\ \mathrm{kg\,m\,s^{-1}}$"], ["distance of its line from O", r"$r_\perp=4\ \mathrm m$"],
                                                            ["angular momentum", r"$l=4\times6=24\ \mathrm{kg\,m^2\,s^{-1}}$"]]}],
             r"Same mass, same speed, both in straight lines: only the ball whose path **misses** O goes round O, so only it has angular momentum about O.",
             c=["am-size", "am-line"]),
    L("am-l2", [r"A 2 kg ball at 3 m/s ($p=6\ \mathrm{kg\,m\,s^{-1}}$) moving along a line 4 m from O: $l=r_\perp p=4\times6=24\ \mathrm{kg\,m^2\,s^{-1}}$.",
                r"The same ball moving along a line **through** O: $r_\perp=0$, so $l=0$.",
                r"The same ball going round a circle of radius 0.5 m about O: $l=mvr=2\times3\times0.5=3\ \mathrm{kg\,m^2\,s^{-1}}$."],
      title="Put numbers in", c=["am-size"]),
    P("am-p3", r"**Surprise: a particle moving in a straight line can have angular momentum.** Let it move with constant "
               r"{{phy11-06-fig-6-19.v|velocity $\mathbf v$}} along {{phy11-06-fig-6-19.line|a straight line}}, and watch it from a point "
               r"{{phy11-06-fig-6-19.O|O}} that is **not** on that line. Play the figure: {{phy11-06-fig-6-19.r|the position vector $\mathbf r$}} "
               r"and {{phy11-06-fig-6-19.angle|the angle $\theta$}} keep changing, but {{phy11-06-fig-6-19.perpendicular|the perpendicular "
               r"distance OM $=r\sin\theta$}} from O to the line never changes.", c=["am-line"]),
    F("phy11-06-fig-6-19", "line_angular_momentum", {"d": 2, "v": 3, "m": 1, "hints": False},
      r"Fig. 6.19: Play to move the particle along its line. Watch $\mathbf r$ and $\theta$ change while OM stays fixed.", c=["am-line"]),
    SEE(EX("am-ex1", r"(Example 6.6) Show that the angular momentum about any point of a single particle moving with constant velocity "
                 r"remains constant throughout the motion.",
       [r"**Which rule?** $l=r_\perp p$: angular momentum depends only on the momentum and the perpendicular distance of its line from O.",
        r"Take the particle at P, with velocity $\mathbf v$, and any point O. Then $\boldsymbol{l}=\mathbf r\times m\mathbf v$ and $l=mvr\sin\theta$.",
        r"$m$ and $v$ are constant. $r\sin\theta$ is OM, the perpendicular distance from O to the line of motion, and the line does not change. "
        r"So $l=mv\cdot\mathrm{OM}$ is constant in size.",
        r"$\boldsymbol{l}$ is perpendicular to the plane of $\mathbf r$ and $\mathbf v$ (into the page in Fig. 6.19), and that plane does not change. "
        r"So the direction is constant too.",
        r"Same size and same direction: $\boldsymbol{l}$ is conserved. The book asks: is there any external torque? No. The velocity is constant, "
        r"so the force is zero and $\boldsymbol\tau=\mathbf r\times\mathbf F=0$. No torque, no change in $\boldsymbol{l}$; the next part shows why "
        r"that is a law."], c=["am-line"]), FADED_LINE),
    CORE(TRAP("am-tr1", r"Do not say \"it moves in a straight line, so its angular momentum is zero\". It is zero only about points **on** "
                        r"the line. About a point a distance $d$ from the line, $l=mvd$.",
              r"Straight-line motion: $l=mvd$ about a point at distance $d$ from the line; zero only on the line.", c=["am-line"])),
    CHK("am-chk", [
        (r"A 2 kg ball moves at 3 m/s along the line $y=4$ m (parallel to the $x$-axis). The size of its angular momentum about the origin:",
         [r"is $24\ \mathrm{kg\,m^2\,s^{-1}}$ at every instant", r"is zero, since it moves in a straight line",
          r"grows as the ball moves away", r"is $6\ \mathrm{kg\,m^2\,s^{-1}}$"], 0,
         r"$l=r_\perp p=4\times(2\times3)=24$, and $r_\perp$, the distance from O to the line, never changes."),
        ("About which point is the angular momentum of a particle moving with constant velocity zero?",
         ["any point on its line of motion", "no point", "only the point where it started", "every point"], 0,
         r"On its line, $\mathbf r$ is parallel to $\mathbf p$, so $\mathbf r\times\mathbf p=0$."),
    ], explain=("A particle moves at constant velocity along a straight line. Why is its angular momentum about a point off the line constant?",
                ["l = m v × (perpendicular distance OM)", "m, v and OM do not change", "the direction, perpendicular to the plane, does not change"]),
        c=["am-size", "am-line"]),
]

# ============================================================== 3. dl/dt = tau
relation = [
    P("rl-p1", r"In linear motion a force changes momentum: $\mathbf F=d\mathbf p/dt$. We now expect the twin rule: a **torque changes "
               r"angular momentum**. Differentiate $\boldsymbol{l}=\mathbf r\times\mathbf p$ and it falls out in three lines.", c=["dl-dt"]),
    DER("rl-der", r"Why $d\boldsymbol{l}/dt=\boldsymbol\tau$", r"$\boldsymbol{l}=\mathbf r\times\mathbf p$, $\mathbf v=d\mathbf r/dt$, $\mathbf p=m\mathbf v$, $\mathbf F=d\mathbf p/dt$",
        [(r"\frac{d\boldsymbol{l}}{dt}=\frac{d}{dt}(\mathbf r\times\mathbf p)=\frac{d\mathbf r}{dt}\times\mathbf p+\mathbf r\times\frac{d\mathbf p}{dt}",
          "product rule (keep the order: r before p)"),
         (r"\frac{d\mathbf r}{dt}\times\mathbf p=\mathbf v\times m\mathbf v=0", "two parallel vectors: their vector product is zero"),
         (r"\mathbf r\times\frac{d\mathbf p}{dt}=\mathbf r\times\mathbf F=\boldsymbol\tau", "Newton's second law, then the definition of torque")],
        r"\frac{d\boldsymbol{l}}{dt}=\boldsymbol\tau", r"$\dfrac{d\boldsymbol{l}}{dt}=\boldsymbol\tau$: torque = rate of change of angular momentum.",
        c=["dl-dt"]),
    FX("rl-f1", "Torque and angular momentum", r"\boldsymbol\tau=\frac{d\boldsymbol{l}}{dt}", r"$\boldsymbol\tau=\dfrac{d\boldsymbol{l}}{dt}$ (twin of $\mathbf F=\dfrac{d\mathbf p}{dt}$)",
       note="Both taken about the same origin O.", c=["dl-dt"]),
    CARDS("rl-cards", "The twin laws, same numbers", [
        {"title": r"Moving along: $\mathbf F=\dfrac{d\mathbf p}{dt}$", "tone": "blue",
         "latex": [r"p:\ 4\to10\ \text{in}\ 2\ \mathrm s", r"F=\frac{\Delta p}{\Delta t}=\frac{10-4}{2}"], "result": r"$F=3\ \mathrm N$"},
        {"title": r"Turning: $\boldsymbol\tau=\dfrac{d\boldsymbol{l}}{dt}$", "tone": "red",
         "latex": [r"l:\ 4\to10\ \text{in}\ 2\ \mathrm s", r"\tau=\frac{\Delta l}{\Delta t}=\frac{10-4}{2}"], "result": r"$\tau=3\ \mathrm{N\,m}$"}],
          caption=r"$p$ in $\mathrm{kg\,m\,s^{-1}}$, $l$ in $\mathrm{kg\,m^2\,s^{-1}}$. The same arithmetic: a force is how fast momentum changes; a torque is how fast angular momentum changes.", c=["dl-dt"]),
    P("rl-p2", r"**What it means.** The time rate of change of the angular momentum of a particle equals the torque on it. A torque is "
               r"what speeds up, slows down or re-points turning motion, just as a force does for motion in a line. And the reverse: "
               r"if the angular momentum of a particle changes, some torque must be acting.", c=["dl-dt"]),
    L("rl-l1", [r"Torque zero $\Rightarrow$ $\boldsymbol{l}$ constant, in size and direction.",
                r"$\boldsymbol{l}$ changing $\Rightarrow$ a torque is acting.",
                r"$\Delta\boldsymbol{l}=\boldsymbol\tau\,\Delta t$ for a steady torque (twin of $\Delta\mathbf p=\mathbf F\,\Delta t$)."],
      title=r"What $d\boldsymbol{l}/dt=\boldsymbol\tau$ tells you", c=["dl-dt"]),
    CORE(TRAP("rl-tr1", r"$\boldsymbol\tau$ and $\boldsymbol{l}$ in this law must be about the **same** point. Torque about one point does not "
                        r"change angular momentum about another.", r"$d\boldsymbol{l}/dt=\boldsymbol\tau$ only with both about the same origin.",
              c=["dl-dt"])),
    CHK("rl-chk", [
        (r"In deriving $d\boldsymbol{l}/dt=\boldsymbol\tau$, the term $\dfrac{d\mathbf r}{dt}\times\mathbf p$ drops out because:",
         [r"$\mathbf v$ and $\mathbf p$ point the same way", r"$\mathbf v$ is perpendicular to $\mathbf p$",
          "the particle is at the origin", "the speed is constant"], 0,
         r"$\mathbf v\times m\mathbf v$: a vector crossed with a parallel vector is zero."),
        (r"The angular momentum of a particle about O rises steadily from $2\hat{\mathbf k}$ to $14\hat{\mathbf k}$ $\mathrm{kg\,m^2\,s^{-1}}$ in 3 s. The torque on it about O is:",
         [r"$4\hat{\mathbf k}$ N m", r"$12\hat{\mathbf k}$ N m", r"$\tfrac{16}{3}\hat{\mathbf k}$ N m", r"$36\hat{\mathbf k}$ N m"], 0,
         r"$\boldsymbol\tau=\Delta\boldsymbol{l}/\Delta t=12\hat{\mathbf k}/3=4\hat{\mathbf k}$ N m. 12 forgets to divide by the time; $16/3$ adds the two values instead of subtracting."),
    ], explain=(r"State the rotational twin of $\mathbf F=d\mathbf p/dt$ and say in words what it tells you.",
                ["τ = dl/dt", "torque is the rate of change of angular momentum", "both about the same origin"]), c=["dl-dt"]),
]

# ============================================================== 4. System of particles
system = [
    P("sy-p1", r"A rigid body is many particles. Its **total** angular momentum about a point is simply the vector sum of the angular "
               r"momenta of all its particles, each about the **same** point.", c=["sys-L"]),
    FX("sy-f1", "Total angular momentum", r"\mathbf L=\sum_{i=1}^{n}\boldsymbol{l}_i=\sum_i\mathbf r_i\times\mathbf p_i",
       r"$\mathbf L=\sum_i\mathbf r_i\times\mathbf p_i$",
       where=[(r"\mathbf r_i", r"position vector of the $i^{\text{th}}$ particle from the chosen origin"),
              (r"\mathbf p_i=m_i\mathbf v_i", r"linear momentum of the $i^{\text{th}}$ particle")], c=["sys-L"]),
    P("sy-p2", r"Each particle obeys $d\boldsymbol{l}_i/dt=\boldsymbol\tau_i$, so adding them all, $d\mathbf L/dt=\sum_i\boldsymbol\tau_i$. "
               r"The force on each particle has two kinds of part: **external** forces (from outside the system) and **internal** forces "
               r"(from the other particles). So the total torque splits as $\boldsymbol\tau=\boldsymbol\tau_{\mathrm{ext}}+\boldsymbol\tau_{\mathrm{int}}$, "
               r"with $\boldsymbol\tau_{\mathrm{ext}}=\sum_i\mathbf r_i\times\mathbf F_i^{\mathrm{ext}}$ and "
               r"$\boldsymbol\tau_{\mathrm{int}}=\sum_i\mathbf r_i\times\mathbf F_i^{\mathrm{int}}$.", c=["sys-L", "sys-int"]),
    P("sy-p3", r"**Why the internal torques cancel.** Take two particles pulling on each other with $\mathbf F$ and $-\mathbf F$ (Newton's "
               r"third law), and assume, as the book does, that the forces act **along the line joining them**. Their torques add to "
               r"$\mathbf r_1\times\mathbf F+\mathbf r_2\times(-\mathbf F)=(\mathbf r_1-\mathbf r_2)\times\mathbf F$. But "
               r"$\mathbf r_1-\mathbf r_2$ points along the line joining the particles, which is the line of $\mathbf F$: parallel vectors, "
               r"so the product is zero. Every pair cancels, so $\boldsymbol\tau_{\mathrm{int}}=0$. A body cannot set itself turning by "
               r"its own internal pulls, just as it cannot push itself along.", c=["sys-int"]),
    L("sy-l1", [r"Add the particles' angular momenta about one point: $\mathbf L=\sum_i\mathbf r_i\times\mathbf p_i$.",
                r"Add their laws: $d\mathbf L/dt=\sum_i\boldsymbol\tau_i=\boldsymbol\tau_{\mathrm{ext}}+\boldsymbol\tau_{\mathrm{int}}$.",
                r"Internal forces cancel in pairs: $\boldsymbol\tau_{\mathrm{int}}=0$.",
                r"So $d\mathbf L/dt=\boldsymbol\tau_{\mathrm{ext}}$."], style="number", title="The law for a system in four steps", c=["sys-law"]),
    FX("sy-f2", "Torque law for a system", r"\frac{d\mathbf L}{dt}=\boldsymbol\tau_{\mathrm{ext}}",
       r"$\dfrac{d\mathbf L}{dt}=\boldsymbol\tau_{\mathrm{ext}}$ (twin of $\dfrac{d\mathbf P}{dt}=\mathbf F_{\mathrm{ext}}$)",
       note=r"The time rate of change of the total angular momentum of a system about a point equals the sum of the **external** torques "
            r"about the same point. It holds for any system: a rigid body, or particles with all kinds of internal motion. For one particle "
            r"there are no internal forces and it reduces to $d\boldsymbol{l}/dt=\boldsymbol\tau$.", c=["sys-law"]),
    CORE(TRAP("sy-tr1", r"Only **external** torques change $\mathbf L$. In a question about a system, do not add the torques of the forces "
                        r"the parts exert on each other; they cancel in pairs.", r"$d\mathbf L/dt$ needs only $\boldsymbol\tau_{\rm ext}$; internal torques cancel.",
              c=["sys-int"])),
    P("sy-p4", r"**Try this: the bicycle rim.** Extend the axle of a bicycle rim on both sides and tie a string to each end, A and B. Hold "
               r"both strings in one hand with the rim vertical; let go of B and the rim simply tilts. Now spin the rim fast "
               r"first, then let go of B. The rim keeps rotating in a vertical plane, and its plane of rotation **turns around string A**: "
               r"the axis of rotation, and with it the angular momentum, **precesses** about A. Holding the spinning rim by string A "
               r"produces a torque, and that torque does not tip the rim over; it keeps turning the **direction** of $\mathbf L$, about an "
               r"axis perpendicular to both $\mathbf L$ and the torque. (The book leaves you to work out how the torque arises and its "
               r"direction: try it with the right-hand rule.)", level="more", c=["sys-law"]),
    CHK("sy-chk", [
        ("Two particles of a system attract each other with equal and opposite forces along the line joining them. Their total torque about any point is:",
         ["zero", "twice the torque of one force", "zero only about their centre of mass", "zero only if they are at rest"], 0,
         r"$(\mathbf r_1-\mathbf r_2)\times\mathbf F=0$ because $\mathbf r_1-\mathbf r_2$ is parallel to $\mathbf F$; this holds about every point."),
        ("The total angular momentum of a system changes only because of:",
         ["external torques", "internal torques", "internal forces", "the motion of its parts relative to each other"], 0,
         r"$d\mathbf L/dt=\boldsymbol\tau_{\mathrm{ext}}$."),
    ], explain=("Why can the internal forces of a body not change its total angular momentum?",
                ["internal forces come in equal and opposite pairs", "each pair acts along the line joining the particles",
                 "so each pair has zero total torque", "only external torques change L"]), c=["sys-int", "sys-law"]),
]

# ============================================================== 5. Conservation
conservation = [
    P("cn-p1", r"If no external force acts, linear momentum stays the same. The twin: if no **external torque** acts, "
               r"angular momentum stays the same. Put $\boldsymbol\tau_{\mathrm{ext}}=0$ in $d\mathbf L/dt=\boldsymbol\tau_{\mathrm{ext}}$:",
      c=["cons"]),
    D("cn-d1", "Conservation of angular momentum", r"If the total external torque on a system of particles is zero, the total angular "
               r"momentum of the system is conserved, i.e. remains constant: $d\mathbf L/dt=0$, so $\mathbf L=$ constant.",
      latex=r"\boldsymbol\tau_{\mathrm{ext}}=0\ \Rightarrow\ \mathbf L=\text{constant}",
      quick=r"$\boldsymbol\tau_{\rm ext}=0\Rightarrow\mathbf L$ constant (twin of momentum conservation).", c=["cons"]),
    P("cn-p2", r"$\mathbf L$ constant is three statements at once: $L_x=K_1$, $L_y=K_2$, $L_z=K_3$, where $K_1,K_2,K_3$ are constants. "
               r"Each component is conserved. In fact each component has its own law, $dL_z/dt=\tau_z$, so if the external torque has **no** "
               r"$z$-component, $L_z$ stays constant even while $L_x$ and $L_y$ change.", c=["cons-components"]),
    P("cn-p3", r"You have already met one case: the particle in a straight line (Example 6.6) had no torque on it, and its $\boldsymbol{l}$ "
               r"stayed constant. Later in this chapter the same law explains why a spinning skater or a diver turns faster by pulling "
               r"the arms in.", c=["cons"]),
    T("cn-t1", ["Situation", "External torque about O", r"Is $\mathbf L$ about O conserved?"], [
        ["No external force at all", "zero", "yes"],
        ["Force always along a line through O", "zero", "yes"],
        ["Two equal, opposite forces on different lines (a couple)", "not zero", "no, even though the net force is zero"],
        [r"Torque with only an $x$-component", r"only $\tau_x$", r"$L_y$ and $L_z$ yes; $L_x$ no"],
    ], title=r"Is $\mathbf L$ conserved?", c=["cons", "cons-components"]),
    CORE(TRAP("cn-tr1", r"The condition is **zero external torque**, not zero external force. A force whose line passes through the origin "
                        r"has zero torque about it, so $\mathbf L$ about that point is still conserved. And two equal and opposite forces on "
                        r"different lines (a couple) add to zero force but do give a torque, so $\mathbf L$ changes.",
              r"Conservation needs $\boldsymbol\tau_{\rm ext}=0$; zero force is neither needed nor enough.", c=["cons"])),
    CHK("cn-chk", [
        ("A particle moves under a force that always points towards a fixed point O. About O, its angular momentum:",
         ["stays constant", "keeps increasing", "is always zero", "changes direction but not size"], 0,
         r"The line of the force passes through O, so $\boldsymbol\tau=\mathbf r\times\mathbf F=0$ about O, and $\boldsymbol{l}$ is conserved."),
        (r"The external torque on a system has only an $x$-component. Which part of $\mathbf L$ is certainly conserved?",
         [r"$L_y$ and $L_z$", r"only $L_x$", r"all of $\mathbf L$", "none of it"], 0,
         r"$dL_y/dt=\tau_y=0$ and $dL_z/dt=\tau_z=0$; only $L_x$ can change."),
    ], explain=("State the law of conservation of angular momentum and compare it with conservation of linear momentum.",
                ["zero external torque", "total L constant: Lx, Ly, Lz each constant", "linear: zero external force keeps P constant"]),
        c=["cons", "cons-components"]),
]

CONCEPTS = {
    "torque-idea": con("tq-p2", "Turning needs where and how", "Same force, different turning: it depends on where the force acts and in which direction."),
    "torque-def": con("tq-d1", "Torque = r × F", r"Torque about O is $\mathbf r\times\mathbf F$, with $\mathbf r$ from O to the point of the force."),
    "torque-size": con("tq-f1", "τ = rF sin θ = r⊥F", r"Only the part of the force across $\mathbf r$ turns; $r_\perp$ is the distance from O to the line of the force."),
    "torque-zero": con("tq-t1", "When torque is zero", "r = 0, F = 0, or the force's line passes through O."),
    "torque-direction": con("tq-p6", "Direction of torque", "Right-handed screw rule; anticlockwise = out of the page, clockwise = into it."),
    "am-def": con("am-d1", "Angular momentum l = r × p", "The moment of momentum, about a chosen origin."),
    "am-size": con("am-f1", "l = rp sin θ = r⊥p", r"Zero when the particle moves along a line through O; $l=mvr$ for circular motion about the centre."),
    "am-line": con("am-p3", "Straight-line motion has l", "About a point off the line, l = m v × (perpendicular distance), constant."),
    "dl-dt": con("rl-der", "τ = dl/dt", "Torque is the rate of change of angular momentum, about the same origin."),
    "sys-L": con("sy-f1", "Total L = Σ rᵢ × pᵢ", "Add the particles' angular momenta about one origin."),
    "sys-int": con("sy-p3", "Internal torques cancel", "Equal, opposite forces along the joining line have zero total torque."),
    "sys-law": con("sy-f2", "dL/dt = τ_ext", "Only external torques change the total angular momentum, for any system."),
    "cons": con("cn-d1", "Conservation of L", "Zero external torque keeps the total angular momentum constant."),
    "cons-components": con("cn-p2", "Each component conserved", "L constant means Lx, Ly, Lz each constant; a zero torque component keeps that L component."),
}

RECAP = [
    r"Turning depends on the force, **where** it acts and **how**: $\boldsymbol\tau=\mathbf r\times\mathbf F$, $\tau=rF\sin\theta=r_\perp F=rF_\perp$, in N m.",
    r"$\tau=0$ when $r=0$, $F=0$, or the line of the force passes through the origin. Torque is always **about a point**.",
    r"$\boldsymbol{l}=\mathbf r\times\mathbf p$, $l=rp\sin\theta=r_\perp p$. A particle moving in a line has $l=mvd$ about a point at distance $d$ from the line.",
    r"$d\boldsymbol{l}/dt=\boldsymbol\tau$ (twin of $\mathbf F=d\mathbf p/dt$); for a system, $d\mathbf L/dt=\boldsymbol\tau_{\rm ext}$, since internal torques cancel in pairs.",
    r"$\boldsymbol\tau_{\rm ext}=0\Rightarrow\mathbf L$ constant: $L_x$, $L_y$, $L_z$ each constant.",
]

order = ["torque", "particle", "relation", "system", "conservation"]
blocks = {"torque": torque, "particle": particle, "relation": relation, "system": system, "conservation": conservation}
NOTE = note("6.7", TOPIC["id"], TOPIC["name"], [sub(*SUB[k], blocks[k]) for k in order], CONCEPTS, RECAP,
            intro=INTRO, intro_title="Turning: the twin of moving along")
NOTE["author"] = {"kind": "llm", "model": "claude-opus-5-5", "mode": "written in session", "spec": "v3 (teacher), gold standard"}
