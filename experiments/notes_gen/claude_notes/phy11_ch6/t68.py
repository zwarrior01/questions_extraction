"""6.8 Equilibrium of a rigid body, written to the v3 teacher plan."""
from build import *

import json
from pathlib import Path

TOPIC = {"id": "2f9bbc73-64ed-4eb3-b1e0-9cd5275a0334", "number": "6.8", "name": "Equilibrium of a rigid body"}
SUB = [
    ("translational-and-rotational-equilibrium", "a24c2e0e-b248-429a-9d46-17bf53334062", "Translational and Rotational Equilibrium"),
    ("6-8-1-principle-of-moments", "5927ea83-a4ef-4ead-9f46-7525ef711cc0", "6.8.1 Principle of moments"),
    ("6-8-2-centre-of-gravity", "ed5e20a2-70db-4e39-bfe4-c022a8f01c48", "6.8.2 Centre of gravity"),
]

# Figure IDs, tools and params come directly from the supplied source record.
_source_path = Path(__file__).resolve().parents[1] / "sources" / "947d3c10-b14d-41c0-a23c-59db601bf2be" / "6.8.json"
_figures = {x["fig_id"]: x for x in json.loads(_source_path.read_text())["figures"]}


def fig(fid, caption, concepts=None):
    src = _figures[fid]
    return F(src["fig_id"], src["tool"], src["params"], caption, c=concepts)


def shared_fig(fid):
    src = _figures[fid]
    return {"fig_id": src["fig_id"], "tool": src["tool"], "params": src["params"]}


FADED_BAR = {"type": "faded", "label": "Your turn: move the load to G", "data": {
    "title": "Move the same 6 kg load to G",
    "problem": r"A 70 cm uniform bar of mass $4.00\ \mathrm{kg}$ rests on knife edges 10 cm from each end. Move the $6.00\ \mathrm{kg}$ load to the bar's centre G. Find the two reactions; use $g=9.8\ \mathrm{m\,s^{-2}}$.",
    "steps": [
        {"show": r"$W=4.00(9.8)=39.2\ \mathrm N$, $W_1=6.00(9.8)=58.8\ \mathrm N$; $R_1+R_2=98.0\ \mathrm N$.", "say": "Convert both masses to weights. The total upward reaction must equal their total weight."},
        {"show": r"$K_1G=K_2G=0.25\ \mathrm m$ and the load acts through G.", "say": "Both reactions have equal arms about G, and neither weight gives a moment about G.",
         "ask": {"prompt": "Moment balance about G gives:", "choices": [r"$R_1=R_2$", r"$R_1=2R_2$", r"$R_1+R_2=0$", r"$R_1-R_2=11.76\ \mathrm N$"], "answer": 0,
                 "why": ["Equal arms make the opposite reaction moments equal.", "This invents unequal reaction arms.", "This is not the force balance.", "That difference belongs to the load at P, not the load at G."]}},
        {"show": r"$R_1=R_2$ and $R_1+R_2=98.0\ \mathrm N$, so $R_1=R_2=49.0\ \mathrm N$.", "say": "Solve the two conditions together.",
         "ask": {"prompt": "Each reaction is:", "choices": [r"$98\ \mathrm N$", r"$49\ \mathrm N$", r"$19.6\ \mathrm N$", r"$58.8\ \mathrm N$"], "answer": 1,
                 "why": ["That is the sum, not each reaction.", "", "That is half the bar's weight only.", "That is the load's weight only."]}},
    ], "result": r"$R_1=R_2=49.0\ \mathrm N$; their sum is $98.0\ \mathrm N$."}}

SPOT_LADDER = {"type": "spot_mistake", "label": "Spot the mistake: the ladder arm", "data": {
    "title": "One line uses the wrong distance",
    "problem": r"A 3 m, 20 kg ladder rests on a frictionless wall. Its foot is 1 m from the wall. Find the wall reaction.",
    "lines": [r"$BC=\sqrt{3^2-1^2}=2\sqrt2\ \mathrm m$.", r"$W=20(9.8)=196\ \mathrm N$ at the midpoint.",
              r"Moments about A: $3F_1-0.5W=0$.", r"So $F_1=32.7\ \mathrm N$."], "wrong": 2,
    "why": r"The 3 m length is along the ladder, but $F_1$ is horizontal. Its perpendicular arm about A is the vertical height $BC=2\sqrt2\ \mathrm m$.",
    "fix": r"$2\sqrt2F_1-0.5(196)=0$, so $F_1=196/(4\sqrt2)=34.6\ \mathrm N$."}}


equilibrium = [
    P("eq-p1", r"A free, light {{phy11-06-fig-6-20a.rod|rod AB}} is pushed by {{phy11-06-fig-6-20a.force-f-a|10 N downward at A}} and {{phy11-06-fig-6-20a.force-f-b|10 N downward at B}}, each {{phy11-06-fig-6-20a.dims|1 m from midpoint C}}. **Predict first:** can its centre move without the rod starting to turn? Can it turn while its centre stays still?"),
    CONTRAST("eq-ct1", "Same rod, one force reversed", shared_fig("phy11-06-fig-6-20a"), [
        {"title": "Same direction", "tone": "blue", "facts": [["forces", r"$10+10=20\ \mathrm N$ downward"], ["moments about C", r"$+10-10=0\ \mathrm{N\,m}$"], ["result", "translation changes; no angular acceleration"]]},
        {"title": "Reverse the force at B", "tone": "red", "facts": [["forces", r"$10-10=0\ \mathrm N$"], ["moments about C", r"$+10+10=+20\ \mathrm{N\,m}$"], ["result", "starting from rest, the rod turns while its centre stays still"]]},
    ], "The two balances test different effects.", c=["eq-partial", "eq-couple"]),
    P("eq-p2", r"With anticlockwise positive, {{phy11-06-fig-6-20b.rod|the same rod}} has a {{phy11-06-fig-6-20b.force-f-a|10 N downward force at A}} and a {{phy11-06-fig-6-20b.force-f-b|10 N upward force at B}}, with {{phy11-06-fig-6-20b.dims|equal 1 m arms from midpoint C}}. C is only our calculation origin; the rod is free. The forces cancel, while their moments add to $+20\ \mathrm{N\,m}$. Starting from rest, the rod turns while its centre stays still."),
    fig("phy11-06-fig-6-20b", "The couple has zero resultant force and a nonzero anticlockwise moment.", ["eq-couple"]),
    D("eq-d1", "Mechanical equilibrium", r"A rigid body is said to be in mechanical equilibrium, if both its linear momentum and angular momentum are not changing with time, or equivalently, the body has neither linear acceleration nor angular acceleration.",
      quick=r"Both total force and total torque must be zero for mechanical equilibrium.", c=["eq-main"]),
    P("eq-p3", r"A rigid body keeps its shape: distances between its particles do not change. Translational motion describes the body moving as a whole; rotational motion describes it turning. Unless stated otherwise, the forces and torques here are external, meaning they come from outside the body. A resultant is the vector sum."),
    FX("eq-f1", "Conditions for mechanical equilibrium", r"\sum_{i=1}^{n}\mathbf F_i=\frac{d\mathbf P}{dt}=\mathbf 0,\qquad \sum_{i=1}^{n}\boldsymbol\tau_i=\frac{d\mathbf L}{dt}=\mathbf 0",
       r"$\sum\mathbf F=\mathbf0$ and $\sum\boldsymbol\tau=\mathbf0$ (about the same fixed origin).",
       where=[(r"n", "number of external forces"), (r"\mathbf F_i", r"the $i$th external force, in newtons (N); dimensions $[\mathrm{MLT^{-2}}]$"),
              (r"\boldsymbol\tau_i=\mathbf r_i\times\mathbf F_i", r"the torque of force $i$ about the chosen origin, in N m; dimensions $[\mathrm{ML^2T^{-2}}]$"),
              (r"\mathbf r_i", "vector from the origin to the force's point of application"),
              (r"\mathbf P", r"total linear momentum, in $\mathrm{kg\,m\,s^{-1}}$"),
              (r"\mathbf L", r"total angular momentum, in $\mathrm{kg\,m^2\,s^{-1}}$"), (r"t", "time, in seconds")],
       note=r"Zero resultant force is the condition for translational equilibrium; zero resultant torque is the condition for rotational equilibrium. The force sum changes $\mathbf P$; the torque sum changes $\mathbf L$. Either may be zero while the other is not. Zero acceleration allows constant velocity.", c=["eq-main"]),
    P("eq-p4", r"Take a light 3 m rod AB, supported at O, 1 m from A and 2 m from B. A 20 N load acts downward at A and a 10 N effort downward at B; the support pushes upward with 30 N. About O, $20(1)-10(2)=0\ \mathrm{N\,m}$, and $30-20-10=0\ \mathrm N$. Both balances hold. The rod could also move at a steady velocity and still have no acceleration."),
    L("eq-l1", [
        {"text": r"In 3D, force balance gives $\sum F_x=\sum F_y=\sum F_z=0$; torque balance gives $\sum\tau_x=\sum\tau_y=\sum\tau_z=0$. Together these are six scalar conditions.", "sub": [r"$F_{ix},F_{iy},F_{iz}$ are the Cartesian components of force $i$; $\tau_{ix},\tau_{iy},\tau_{iz}$ are the components of its torque."]},
        r"For coplanar forces (all in one plane), use two perpendicular force sums in that plane and the torque sum perpendicular to it.",
        r"For a particle, only $\sum\mathbf F=\mathbf0$ applies; its forces are concurrent, meaning their lines meet at the particle.",
    ], title="How many conditions?", c=["eq-components"]),
    P("eq-p5", r"**Why can we move the origin?** If the total force is zero, the total torque is the same about every origin."),
    DER("eq-der", "Why torque is origin-independent when force balance holds", r"$\sum_i\mathbf F_i=\mathbf0$; the new origin is displaced by $\mathbf a$",
        [(r"\sum_i\boldsymbol\tau_i'=\sum_i(\mathbf r_i-\mathbf a)\times\mathbf F_i", "Use each force's position from the new origin."),
         (r"=\sum_i\mathbf r_i\times\mathbf F_i-\sum_i\mathbf a\times\mathbf F_i", "Distribute the vector product over the sum."),
         (r"=\sum_i\boldsymbol\tau_i-\mathbf a\times\sum_i\mathbf F_i", "The same displacement vector factors out of the force sum."),
         (r"=\sum_i\boldsymbol\tau_i", "The resultant force is zero, so the extra torque is zero.")],
        r"\sum_i\boldsymbol\tau_i'=\sum_i\boldsymbol\tau_i", r"With zero resultant force, changing origin does not change total torque.", c=["eq-origin"]),
    D("eq-d2", "Couple", r"A pair of forces of equal magnitude but acting in opposite directions with different lines of action.", quick=r"A couple has zero resultant force but a nonzero turning effect.", c=["eq-couple"]),
    FX("eq-f2", "Moment of a couple", r"\boldsymbol\tau=\overrightarrow{AB}\times\mathbf F,\qquad \tau=Fd_\perp",
       r"$\tau=Fd_\perp$: force size times perpendicular separation of its lines.",
       where=[(r"F", "magnitude of either force, in N"), (r"d_\perp", "perpendicular separation between the force lines, in m"), (r"\tau", "couple moment, in N m")],
       note=r"A force $-\mathbf F$ acts at A, and $\mathbf F$ acts at B; $\overrightarrow{AB}$ points from A to B. The result does not depend on the origin.", c=["eq-couple", "eq-origin"]),
    P("eq-p6", r"Two everyday couples: turning a bottle {{phy11-06-fig-6-21a.rod|lid}} with {{phy11-06-fig-6-21a.force-f-1|one finger force}} and {{phy11-06-fig-6-21a.force-f-2|the opposite finger force}}; and turning a {{phy11-06-fig-6-21b.rod|compass needle}} on its {{phy11-06-fig-6-21b.supports|support}}. Earth’s field pulls the {{phy11-06-fig-6-21b.force-f-n|north pole northward}} and the {{phy11-06-fig-6-21b.force-f-s|south pole southward}} with equal forces. Except when the needle points north–south, their lines differ, so they form a couple."),
    fig("phy11-06-fig-6-21a", "Opposite finger forces turn the bottle lid without translating it.", ["eq-couple"]),
    fig("phy11-06-fig-6-21b", "The magnetic forces form a couple unless the needle points north–south.", ["eq-couple"]),
    P("eq-p7", r"**Example 6.7.** Choose {{phy11-06-fig-6-22.points|O as origin and A and B as the application points}}. The position vectors are {{phy11-06-fig-6-22.vector-1|$\mathbf r_1=\overrightarrow{OA}$}} and {{phy11-06-fig-6-22.vector-2|$\mathbf r_2=\overrightarrow{OB}$}}; the forces are {{phy11-06-fig-6-22.vector-3|$\mathbf F$ at B}} and {{phy11-06-fig-6-22.vector-4|$-\mathbf F$ at A}}."),
    fig("phy11-06-fig-6-22", "The couple moment reduces to $\\overrightarrow{AB}\\times\\mathbf F$.", ["eq-origin"]),
    DER("eq-ex-der", "Why a couple moment is origin-independent", r"$\mathbf r_1=\overrightarrow{OA}$, $\mathbf r_2=\overrightarrow{OB}$; $\mathbf F$ acts at B and $-\mathbf F$ at A.", [
        (r"\boldsymbol\tau=\mathbf r_1\times(-\mathbf F)+\mathbf r_2\times\mathbf F", "Add the moments of the two forces about the same origin."),
        (r"=(\mathbf r_2-\mathbf r_1)\times\mathbf F", "Distribute the vector product and collect the common force."),
        (r"=\overrightarrow{AB}\times\mathbf F", r"Since $\mathbf r_1+\overrightarrow{AB}=\mathbf r_2$."),
    ], r"\boldsymbol\tau=\overrightarrow{AB}\times\mathbf F", r"The couple moment depends on AB and F, not the chosen origin.", c=["eq-origin", "eq-couple"]),
    SEE(EX("eq-ex1", "(Example 6.7) Show that the moment of a couple does not depend on the point about which moments are taken.", [
        r"**Which rule?** Add the two moments about the same origin.",
        r"Let $\mathbf r_1=\overrightarrow{OA}$ and $\mathbf r_2=\overrightarrow{OB}$, with $\mathbf F$ at B and $-\mathbf F$ at A.",
        r"Check: $\overrightarrow{AB}$ and $\mathbf F$ do not change when O moves, so neither does the couple moment. About C: $10(1)+10(1)=20\ \mathrm{N\,m}$; about A: $0+10(2)=20\ \mathrm{N\,m}$.",
    ], c=["eq-origin", "eq-couple"]), {"type": "spot_mistake", "label": "Spot the mistake: the moments", "data": {"title": "One line has the wrong sign", "problem": "A 10 N couple acts at the ends of a 2 m rod. Find its moment about the midpoint.", "lines": ["The forces cancel: net force is zero.", "Each force has a 1 m arm.", "Net moment = 10(1) - 10(1) = 0 N m.", "So the rod cannot turn."], "wrong": 2, "why": "The forces act in opposite directions at different ends, so their moments have the same sense.", "fix": "Add the moments: 10(1)+10(1)=20 N m."}}),
    CORE(TRAP("eq-tr1", r"**Equal and opposite forces do not always cancel their torques.** In the 10 N couple, both moments turn the same way: $10+10=20\ \mathrm{N\,m}$, not zero.", r"For a couple, force cancels; same-sense moments add.", ["eq-couple"])),
    CORE(TRAP("eq-tr2", r"**Zero torque about C does not mean zero torque about every point** if the net force is nonzero. Two 10 N downward forces have zero moment about midpoint C, but $-20\ \mathrm{N\,m}$ about A. Origin-independence requires $\sum\mathbf F=0$.", r"Torque is origin-independent only when the resultant force is zero.", ["eq-origin"])),
    CORE(TRAP("eq-tr3", "**Equilibrium does not mean stationary.** A body moving at constant velocity has zero acceleration and can be in equilibrium.", "No acceleration allows steady motion.", ["eq-main"])),
    CORE(TIP("eq-tip", "Draw every external force. Choose one origin and positive turning sense. Add force components and moments separately. Check both sums are zero and keep N separate from N m. Include a support force only when the support acts on the body.")),
    CHK("eq-chk", [
        ("Two 10 N downward forces act at opposite ends of a free 2 m light rod. About its midpoint, which result holds?", [r"$\sum F=0$, $\sum\tau=20\ \mathrm{N\,m}$", r"$\sum F=20\ \mathrm N$ downward, $\sum\tau=0$", "Both sums are zero", r"$\sum F=20\ \mathrm N$ downward, $\sum\tau=20\ \mathrm{N\,m}$"], 1, "Both forces point down, so their force sum is 20 N downward; their opposite-sense moments cancel. A mistakes it for a couple; C cancels forces in the same direction; D adds opposite-sense moments."),
        ("Equal opposite forces act at different points on parallel, distinct lines. Which is true?", ["Both balances necessarily hold", "Force is nonzero and torque is zero", "Force is zero and torque is nonzero", "Torque depends on the origin"], 2, "A couple has zero net force but a nonzero moment. A forgets its moment; B swaps which sum vanishes; D ignores the zero resultant force."),
    ], explain=("Why does a rigid body need two equilibrium conditions, and what changes if the origin moves?", ["Force controls change of total linear momentum; torque controls change of total angular momentum.", "Both sums must be zero.", r"An origin shift adds $-\mathbf a\times\sum\mathbf F$, which is zero when the resultant force is zero."]), c=["eq-main", "eq-origin"]),
]


lever = [
    P("lv-p1", r"A light horizontal 3 m rod rests on a pivot 1 m from its left end. Put a downward 20 N load at that end and a downward 10 N push at the other end. **Predict first:** which side goes down?"),
    P("lv-p2", r"The {{phy11-06-fig-6-23.rod|light rod}} turns about its {{phy11-06-fig-6-23.supports|fulcrum O}}. The {{phy11-06-fig-6-23.force-f-1|20 N downward load}} and {{phy11-06-fig-6-23.force-f-2|10 N downward effort}} act at the {{phy11-06-fig-6-23.dims|1 m load arm and 2 m effort arm}}; the support's {{phy11-06-fig-6-23.force-r|30 N upward reaction}} balances them. Both moments are 20 N m in opposite senses, so the rod balances."),
    fig("phy11-06-fig-6-23", "On the supported 3 m rod, both equilibrium conditions hold.", ["lv-principle"]),
    D("lv-d1", "Ideal lever", r"An ideal lever is essentially a light (i.e. of negligible mass) rod pivoted at a point along its length. This point is called the fulcrum.", quick="A lever pivots at its fulcrum.", c=["lv-principle"]),
    D("lv-d2", "Principle of moments for a lever", r"Load arm $\times$ load $=$ effort arm $\times$ effort.", latex=r"d_1F_1=d_2F_2", quick=r"Balance the opposing moments: $d_1F_1=d_2F_2$.", c=["lv-principle"]),
    FX("lv-f1", "Force and moment balance", r"R-F_1-F_2=0,\qquad d_1F_1-d_2F_2=0",
       r"The load is the weight to be lifted; the effort is the force applied to lift it. The support reaction is the contact force exerted by the support. Force balance finds the reaction; moment balance relates load and effort.",
       where=[(r"R", "upward support reaction at O, in N"), (r"F_1", "downward load, in N"), (r"F_2", "downward effort, in N"),
              (r"d_1", "load arm: perpendicular distance to the load's line, in m"), (r"d_2", "effort arm: perpendicular distance to the effort's line, in m")],
       note=r"Moments are in N m, with dimensions $[\mathrm{ML^2T^{-2}}]$. The reaction acts at O, so its moment there is zero. Here $R=20+10=30\ \mathrm N$ and $1(20)-2(10)=0\ \mathrm{N\,m}$.", c=["lv-principle"]),
    CARDS("lv-cards", "Two balances on the same rod", [
        {"title": "Force balance", "tone": "blue", "latex": [r"R-F_1-F_2=0", r"R=20+10"], "result": r"$R=30\ \mathrm N$ upward"},
        {"title": "Moment balance about O", "tone": "red", "latex": [r"d_1F_1-d_2F_2=0", r"1\times20-2\times10=0"], "result": r"$0\ \mathrm{N\,m}$"}],
        caption="Both balances hold together.", c=["lv-principle"]),
    SEE(EX("lv-ex1", "A 20 N load is 1 m from the fulcrum and the effort is 2 m away. Find the effort and reaction.", [
        r"**Which rule?** Balance moments about the fulcrum, then balance forces.",
        r"Take moments about O: $20(1)-E(2)=0$, so $E=10\ \mathrm N$.",
        r"Vertical force balance gives $R-20-10=0$, so $R=30\ \mathrm N$ upward.",
        r"Check: $20(1)-10(2)=0\ \mathrm{N\,m}$ and $30-20-10=0\ \mathrm N$. Both sums vanish.",
    ], c=["lv-principle"])),
    P("lv-p3", r"Why does the 10 N effort balance 20 N? Its arm is twice as long, so it turns as strongly. The mechanical advantage is the load divided by the effort. If the effort arm is longer than the load arm, a smaller effort can balance a larger load; a slightly larger effort can lift it."),
    FX("lv-f2", "Mechanical advantage", r"\mathrm{M.A.}=\frac{F_1}{F_2}=\frac{d_2}{d_1}", r"$\mathrm{M.A.}=F_1/F_2=d_2/d_1$ (dimensionless).",
       where=[(r"F_1/F_2", "load-to-effort ratio"), (r"d_2/d_1", "effort-arm to load-arm ratio")],
       note=r"For our rod, $20/10=2/1=2$.", c=["lv-advantage"]),
    L("lv-l1", [r"Fulcrum: pivot O.", r"Load and load arm: $20\ \mathrm N$ and $1\ \mathrm m$.", r"Effort and effort arm: $10\ \mathrm N$ and $2\ \mathrm m$.", r"Support reaction: $30\ \mathrm N$ upward in the vertical balanced case."], title="Name each part of our lever", c=["lv-principle"]),
    P("lv-p4", r"The moment rule also works if both parallel forces make $30^\circ$ with the rod. Their distances along the rod are still 1 m and 2 m, but their perpendicular arms are $1\sin30^\circ=0.5$ m and $2\sin30^\circ=1$ m. Their opposing moments are $20(0.5)=10\ \mathrm{N\,m}$ and $10(1)=10\ \mathrm{N\,m}$."),
    P("lv-p5", r"**Predict before play:** a separate 4 m seesaw has a 20 N load 1 m left of the fulcrum and a 10 N effort 3 m to its right. Which way will it turn?"),
    P("lv-p6", r"On the {{phy11-06-extra-seesaw-unbalanced.rod|4 m rod}}, the {{phy11-06-extra-seesaw-unbalanced.supports|fulcrum}} leaves {{phy11-06-extra-seesaw-unbalanced.force-f-1|a 20 N load}} with a {{phy11-06-extra-seesaw-unbalanced.force-f-2|10 N effort}} at the {{phy11-06-extra-seesaw-unbalanced.dims|1 m and 3 m arms}}. Its {{phy11-06-extra-seesaw-unbalanced.net|net readout}} shows the applied forces and their moment."),
    fig("phy11-06-extra-seesaw-unbalanced", "Unequal moments tip the seesaw toward the larger, clockwise moment.", ["lv-principle"]),
    P("lv-p7", r"The moments are $20\ \mathrm{N\,m}$ anticlockwise and $30\ \mathrm{N\,m}$ clockwise, so the net moment is $10\ \mathrm{N\,m}$ clockwise. The force readout omits the support reaction."),
    CORE(TRAP("lv-tr1", r"**The greater force does not always win.** Here $20\ \mathrm N$ is larger than $10\ \mathrm N$, but $20(1)=10(2)$, so the moments balance.", "Compare force times arm, not force alone.", ["lv-principle"])),
    CORE(TRAP("lv-tr2", r"Do not add $30(1)$ for the support reaction about O. Its arm is zero because it acts at O.", "A force through the moment origin has zero moment.", ["lv-principle"])),
    CORE(TRAP("lv-tr3", r"Mechanical advantage is a ratio, not a sum: $F_1/F_2=20/10=2$ here.", "M.A. is load divided by effort.", ["lv-advantage"])),
    CORE(TIP("lv-tip", "Mark the fulcrum, force directions and perpendicular arms. Choose anticlockwise positive. Write moment balance, then force balance if a support reaction is requested. Check N m for moments and N for forces.")),
    CHK("lv-chk", [
        ("In our rod, move the 10 N effort to 1 m from O and keep the 20 N load 1 m away. What is the net moment?", [r"$10\ \mathrm{N\,m}$ anticlockwise", r"$10\ \mathrm{N\,m}$ clockwise", "Zero", r"$30\ \mathrm{N\,m}$ anticlockwise"], 0, "The load gives 20 N m anticlockwise and the effort gives 10 N m clockwise, leaving 10 N m anticlockwise. B reverses the senses; C treats unequal forces as equal moments; D adds opposite moments."),
        ("A lever in equilibrium has a 20 N load at 1 m and an effort at 2 m. Which effort and mechanical advantage are correct?", ["40 N, 0.5", "10 N, 2", "10 N, 0.5", "20 N, 1"], 1, "Moment balance gives effort 10 N; M.A. is load/effort = 2. A reverses the arm ratio; C reverses the force ratio; D ignores the different arms."),
    ], explain=("Why can a 10 N effort balance a 20 N load, and what is the upward support reaction?", ["The effort arm is 2 m while the load arm is 1 m.", "Both moments are 20 N m in opposite senses; the reaction has zero moment about O.", r"The reaction is $R=20+10=30\ \mathrm N$ upward."]), c=["lv-principle", "lv-advantage"]),
]


gravity = [
    P("cg-p1", r"A uniform 4 kg, 3 m rod balances on a narrow support. **Predict first:** where should the support go?"),
    P("cg-p2", r"The {{phy11-06-fig-6-24.lamina|irregular cardboard}} balances horizontally on a {{phy11-06-fig-6-24.support|pencil tip}} at {{phy11-06-fig-6-24.G|G}}. The {{phy11-06-fig-6-24.forces|upward reaction R}} balances the total weight $Mg$; the individual weights $m_1g$, $m_2g$, and so on have zero total torque about G, or the card would tilt."),
    fig("phy11-06-fig-6-24", "At G, the upward reaction balances the total weight and gravity's torques cancel.", ["cg-definition"]),
    P("cg-p2b", r"For the uniform rod, place the support 1.5 m from A: its weight acts through that point. An irregular card can balance at a point that is not its geometric centre."),
    D("cg-d1", "Centre of gravity", r"We may therefore, define the CG of a body as that point where the total gravitational torque on the body is zero.", quick=r"About G, the total gravitational torque is zero.", c=["cg-definition"]),
    P("cg-p3", r"The body's total weight can be treated as acting through G when finding its torque. For a body made of particles, take each $\mathbf r_i$ from G; the $i$th particle has mass $m_i$ and weight $m_i\mathbf g$."),
    FX("cg-f1", "Total gravitational torque about G", r"\boldsymbol\tau_g=\sum_i\boldsymbol\tau_i=\sum_i\mathbf r_i\times m_i\mathbf g=\mathbf0",
       r"$\sum_i\mathbf r_i\times m_i\mathbf g=\mathbf0$ (Eq. 6.33).",
       where=[(r"\mathbf r_i", "position vector of particle i from G, in m"), (r"m_i", "mass of particle i, in kg"), (r"\mathbf g", r"gravitational acceleration, in $\mathrm{m\,s^{-2}}$"), (r"\boldsymbol\tau_g", r"total gravitational torque, in N m; dimensions $[\mathrm{ML^2T^{-2}}]$")], c=["cg-definition"]),
    P("cg-p4", r"In uniform gravity, every particle has the same $\mathbf g$. If positions are measured from the centre of mass C, then $\sum_i m_i\mathbf r_i=\mathbf0$ by the centre-of-mass definition. So $\sum_i\mathbf r_i\times m_i\mathbf g=(\sum_i m_i\mathbf r_i)\times\mathbf g=\mathbf0$, and C is a centre of gravity: G and C coincide. Centre of mass depends only on how the mass is spread, not on gravity."),
    T("cg-t1", ["Situation", "Centre of mass C", "Centre of gravity G"], [
        ["Small body, uniform gravity", "defined", "same point as C"],
        ["Very extended body, gravity varies across it", "defined", "may differ from C"],
        ["Gravity-free space", "defined", "no unique G"],
    ], title="When are G and C the same point?"),
    P("cg-p5", r"For our uniform 4 kg rod, model its two equal halves as 2 kg each, with centres 0.75 m on either side of G. Each weighs $2(9.8)=19.6\ \mathrm N$, so the torques are $+0.75(19.6)=+14.7\ \mathrm{N\,m}$ and $-0.75(19.6)=-14.7\ \mathrm{N\,m}$. The total weight is $4(9.8)=39.2\ \mathrm N$, so a support at G pushes up with 39.2 N."),
    P("cg-p6", r"**Predict:** when a hanging card stops swinging, where is G compared with the suspension point? Suspend the {{phy11-06-fig-6-25.lamina|irregular card}} from {{phy11-06-fig-6-25.support|A}} and mark the vertical $AA_1$. Repeat from B and C to mark $BB_1$ and $CC_1$. The {{phy11-06-fig-6-25.lines|verticals}} meet at {{phy11-06-fig-6-25.G|G}}."),
    fig("phy11-06-fig-6-25", "Suspend from different points; the intersection of the verticals locates G.", ["cg-suspend"]),
    P("cg-p7", r"At rest, the support force has zero moment about the suspension point, so the weight's line must pass through it or the card would turn. For a small card in uniform gravity, the intersection also locates its centre of mass."),
    P("cg-p8", r"**Example 6.8.** The {{phy11-06-fig-6-26.rod|70 cm uniform bar}} rests on {{phy11-06-fig-6-26.supports|knife edges $K_1,K_2$}}. Its reactions are {{phy11-06-fig-6-26.force-r-1|$R_1$}} and {{phy11-06-fig-6-26.force-r-2|$R_2$}}; {{phy11-06-fig-6-26.force-w-1|the load weight $W_1$ acts at P}} and {{phy11-06-fig-6-26.force-w|the bar weight W acts at G}}."),
    fig("phy11-06-fig-6-26", "The bar rests on two knife edges; its own weight acts at midpoint G.", ["cg-reactions"]),
    SEE(EX("cg-ex68", r"(Example 6.8) A 70 cm uniform bar of mass 4.00 kg rests on knife edges 10 cm from each end. A 6.00 kg load hangs 30 cm from one end. Find the reactions; use $g=9.8\ \mathrm{m\,s^{-2}}$.", [
        r"**Which rule?** Set the vertical force sum to zero and take moments about G.",
        r"The bar rests on the two supports; the load and bar weights act down, and support reactions act up.",
        r"The bar has a uniform cross-section and is homogeneous (made of the same material throughout), so G is at its midpoint. Each knife edge is a narrow support. Thus $AG=35$ cm, $AP=30$ cm, so $PG=5$ cm; $K_1G=K_2G=25$ cm. Convert: $W=4.00(9.8)=39.2\ \mathrm N$, $W_1=6.00(9.8)=58.8\ \mathrm N$.",
        r"Vertical balance: $R_1+R_2-39.2-58.8=0$, so $R_1+R_2=98.00\ \mathrm N$.",
        r"About G, anticlockwise positive: $-0.25R_1+0.05(58.8)+0.25R_2=0$. Thus $R_1-R_2=11.76\ \mathrm N$.",
        r"Add and subtract: $R_1=(98.00+11.76)/2=54.88\ \mathrm N$; $R_2=(98.00-11.76)/2=43.12\ \mathrm N$ (about 55 N and 43 N upward).",
        r"Check: $54.88+43.12=98.00\ \mathrm N$; torque $-13.72+2.94+10.78=0\ \mathrm{N\,m}$. The load is closer to $K_1$, so the larger reaction at $K_1$ makes sense.",
    ], c=["cg-reactions"]), FADED_BAR),
    P("cg-p9", r"**Example 6.9.** The {{phy11-06-fig-6-27.rod|3 m ladder}} rests between the {{phy11-06-fig-6-27.walls|floor and smooth wall}}. The {{phy11-06-fig-6-27.force-f-1|wall reaction $F_1$}} is horizontal; the {{phy11-06-fig-6-27.force-w|weight W acts at D}}. The floor supplies {{phy11-06-fig-6-27.force-n|normal force N}}, a contact force perpendicular to the floor, and {{phy11-06-fig-6-27.force-f|friction F towards the wall}}; their {{phy11-06-fig-6-27.force-f-2|resultant is $F_2$}}."),
    fig("phy11-06-fig-6-27", "For the ladder, resolve the floor reaction into normal force and friction.", ["cg-reactions"]),
    SEE(EX("cg-ex69", "(Example 6.9) A uniform 3 m ladder of mass 20 kg leans on a frictionless wall. Its foot is 1 m from the wall. Find the wall and floor reactions.", [
        r"**Which rule?** Resolve forces horizontally and vertically, then take moments about the foot A.",
        r"The wall reaction is horizontal, weight acts at midpoint D, and the floor reaction has normal and friction components.",
        r"Geometry: $BC=\sqrt{3^2-1^2}=\sqrt8=2\sqrt2\ \mathrm m$. The weight is $W=20(9.8)=196.0\ \mathrm N$. Since the wall is frictionless, it exerts no vertical force; floor friction prevents the foot sliding away.",
        r"Vertical force balance: $N-W=0$, so $N=196.0\ \mathrm N$. Horizontal balance: $F-F_1=0$, so $F=F_1$.",
        r"Take anticlockwise positive about A: $2\sqrt2F_1-0.5W=0$, so $F_1=196/(4\sqrt2)=34.6482\ldots\simeq34.6\ \mathrm N$. Therefore $F=34.6\ \mathrm N$.",
        r"The floor reaction is $F_2=\sqrt{N^2+F^2}=\sqrt{196^2+(196/(4\sqrt2))^2}=196\sqrt{33/32}=199.038\ldots\simeq199.0\ \mathrm N$. Its angle is $\alpha=\tan^{-1}(N/F)=\tan^{-1}(4\sqrt2)=79.975\ldots^\circ\simeq80^\circ$ above horizontal.",
        r"Check with the unrounded force: $2\sqrt2[196/(4\sqrt2)]-0.5(196)=98-98=0\ \mathrm{N\,m}$. Horizontally $F=F_1$ and vertically $N=W$, so both force sums vanish.",
    ], c=["cg-reactions"]), SPOT_LADDER),
    CORE(TRAP("cg-tr1", "G need not be the geometric centre of an irregular or nonuniform body.", "Use the mass distribution or balance/suspension method to locate G.", ["cg-definition"])),
    CORE(TRAP("cg-tr2", r"Zero total gravitational torque does not mean each particle's torque is zero: $+14.7$ and $-14.7\ \mathrm{N\,m}$ cancel.", "Add the individual signed torques; they can cancel.", ["cg-definition"])),
    CORE(TRAP("cg-tr3", r"Mass is not weight: a $4\ \mathrm{kg}$ body weighs $39.2\ \mathrm N$ when $g=9.8\ \mathrm{m\,s^{-2}}$.", "Convert mass to weight with $W=mg$.", ["cg-definition"])),
    CORE(TIP("cg-tip", "Draw the free-body diagram. Mark where each weight acts and convert masses to forces. Resolve horizontal and vertical forces. Choose a moment point that removes unknown forces. Check both force sums, the moment sum, and the units.")),
    CHK("cg-chk", [
        (r"A uniform 4 kg, 3 m rod is supported at its midpoint in uniform gravity. Take $g=9.8\ \mathrm{m\,s^{-2}}$. What is the upward reaction?", ["4 N", "19.6 N", "39.2 N", "78.4 N"], 2, "The reaction balances the whole weight, $4(9.8)=39.2$ N. A treats kg as N; B counts half the rod; D doubles the total weight."),
        ("A card hangs at rest from A and its weight is nonzero. Where is G?", ["Necessarily at A", "On the vertical through A", "On the horizontal through A", "At the geometric centre"], 1, "The weight must have zero moment about A, so its line through G is vertical through A. A confuses the vertical line with the point; C is generally a turning line; D assumes a symmetric shape and mass."),
    ], explain=("How do two suspensions locate G, and when is it also the centre of mass?", ["Hang the body and mark the vertical through the first support; repeat from another point.", "G is at the intersection because the weight's line passes through each support at rest.", "In uniform gravity, G coincides with the centre of mass."]), c=["cg-definition", "cg-com"]),
]


CONCEPTS = {
    "eq-main": con("eq-d1", "Mechanical equilibrium", "Both the resultant force and resultant torque must vanish."),
    "eq-partial": con("eq-ct1", "Two separate balances", "Force balance controls translation; torque balance controls turning."),
    "eq-components": con("eq-l1", "Scalar equilibrium conditions", "Use two in-plane force sums and one perpendicular torque sum for coplanar forces."),
    "eq-origin": con("eq-der", "When torque is origin-independent", "The net force must be zero for a shift of origin to leave total torque unchanged."),
    "eq-couple": con("eq-d2", "A couple", "Equal opposite forces on different lines cancel in force but add in moment."),
    "lv-principle": con("lv-d2", "Principle of moments", "Compare force times perpendicular arm on the two sides of the fulcrum."),
    "lv-advantage": con("lv-f2", "Mechanical advantage", "M.A. is load divided by effort, equal to effort arm divided by load arm."),
    "cg-definition": con("cg-d1", "Centre of gravity", "G is the point about which total gravitational torque is zero."),
    "cg-com": con("cg-p4", "Centre of gravity and centre of mass", "They coincide in uniform gravity; mass distribution defines the centre of mass."),
    "cg-suspend": con("cg-p7", "Locate G by suspension", "Intersect verticals marked when the body hangs at rest."),
    "cg-reactions": con("cg-ex68", "Solve support reactions", "Use force balance and moments about a useful point."),
}

RECAP = [
    r"Mechanical equilibrium needs both $\sum\mathbf F=\mathbf0$ and $\sum\boldsymbol\tau=\mathbf0$ about the same origin.",
    r"A couple has zero resultant force but a nonzero moment; its moment is independent of origin.",
    r"For a lever, load arm $\times$ load $=$ effort arm $\times$ effort; $\mathrm{M.A.}=F_1/F_2=d_2/d_1$.",
    r"The centre of gravity is where total gravitational torque is zero; in uniform gravity it coincides with the centre of mass.",
    r"For support reactions, convert mass to weight, resolve forces, take moments about a useful point, and check both balances.",
]

NOTE = note(TOPIC["number"], TOPIC["id"], TOPIC["name"], [sub(*meta, blocks) for meta, blocks in zip(SUB, [equilibrium, lever, gravity])], CONCEPTS, RECAP)
NOTE["author"] = {"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}
