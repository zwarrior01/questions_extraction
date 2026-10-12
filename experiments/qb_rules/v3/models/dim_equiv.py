"""DIM-EQUIV: which pair of quantities has the same dimensions (rule PHY-UM-02).

Truth is computed from the knowledge base, never asserted. Pairs are either simple (two named quantities) or compound
(a product or quotient against a named quantity); all four options of an item share one form so the form is not a
cue. False pairs are chosen for name similarity or a familiar formula link (the rule's misconception: equating
quantities because their names or formulas look related). Variants: same (one true pair, L2) and not_same (three true
pairs, find the odd one, L3: every pair must be checked).
"""
import kb
from common import problem

SIMPLE_TRUE = [("torque", "work"), ("Planck constant", "angular momentum"), ("pressure", "energy density"), ("surface tension", "spring constant"),
               ("impulse", "momentum"), ("frequency", "angular velocity"), ("velocity gradient", "frequency"), ("specific latent heat", "gravitational potential"),
               ("stress", "Young's modulus"), ("energy density", "Young's modulus"), ("stress", "pressure")]
SIMPLE_FALSE = [("specific heat capacity", "specific latent heat", "both are 'heat per unit mass' quantities, but specific heat capacity is also per kelvin"),
                ("stress", "strain", "the names go together, but strain is a ratio of lengths and has no dimensions"),
                ("force", "pressure", "pressure is force per unit area"), ("momentum", "angular momentum", "angular momentum has an extra length"),
                ("work", "power", "power is work per unit time"), ("gravitational constant", "acceleration due to gravity", "both are written with g, but G relates force, masses and distance"),
                ("velocity gradient", "acceleration", "both involve a change of velocity, but a velocity gradient is per unit length, not per unit time"),
                ("torque", "force", "torque has an extra length"), ("impulse", "force", "impulse is force times time"),
                ("angular velocity", "speed", "angular velocity has no length"), ("surface tension", "energy", "surface tension is energy per unit area"),
                ("spring constant", "force", "the spring constant is force per unit extension"), ("moment of inertia", "mass", "moment of inertia has an extra length squared"),
                ("linear mass density", "density", "linear mass density is per unit length, density per unit volume")]
# compound: ({name: power}, text) vs simple name
COMPOUND = [({"force": 1, "speed": 1}, "force \\times speed", "power"), ({"pressure": 1, "volume": 1}, "pressure \\times volume", "energy"),
            ({"momentum": 1, "speed": 1}, "momentum \\times speed", "energy"), ({"force": 1, "time": 1}, "force \\times time", "momentum"),
            ({"surface tension": 1, "area": 1}, "surface tension \\times area", "energy"), ({"Planck constant": 1, "frequency": 1}, "Planck constant \\times frequency", "energy"),
            ({"coefficient of viscosity": 1, "velocity gradient": 1}, "viscosity \\times velocity gradient", "stress"),
            ({"angular momentum": 1, "angular velocity": 1}, "angular momentum \\times angular velocity", "energy"),
            ({"energy": 1, "time": -1}, "energy / time", "power"), ({"force": 1, "length": 1}, "force \\times distance", "torque"),
            ({"momentum": 1, "time": -1}, "momentum / time", "force"), ({"torque": 1, "angular velocity": 1}, "torque \\times angular velocity", "power"),
            ({"spring constant": 1, "length": 1}, "spring constant \\times extension", "force"), ({"density": 1, "speed": 2}, "density \\times speed^2", "pressure"),
            ({"force": 1, "area": 1}, "force \\times area", "energy"), ({"pressure": 1, "area": 1}, "pressure \\times area", "energy"),
            ({"momentum": 1, "length": 1}, "momentum \\times distance", "energy"), ({"power": 1, "time": -1}, "power / time", "energy"),
            ({"force": 1, "speed": 1}, "force \\times speed", "energy"), ({"mass": 1, "acceleration": 1}, "mass \\times acceleration", "momentum"),
            ({"surface tension": 1, "length": 1}, "surface tension \\times length", "energy")]


def cdim(d):
    out = kb.ZERO
    for n, e in d.items():
        out = kb.dadd(out, kb.dscale(kb.qdim(n), e))
    return out


def generate(rng, variant=None, level=None):
    for _ in range(200):
        var = variant or rng.choice(["same", "not_same"])
        lv = "L2" if var == "same" else "L3"
        if level and lv != level:
            continue
        form = rng.choice(["simple", "compound"])
        if form == "simple":
            # truth is recomputed here: a list entry in the wrong list is dropped, never shipped
            trues = [(a, b, f"both are {kb.dim_tex(kb.qdim(a))}") for a, b in SIMPLE_TRUE if kb.qdim(a) == kb.qdim(b)]
            falses = [(a, b, f"{why}: {kb.dim_tex(kb.qdim(a))} and {kb.dim_tex(kb.qdim(b))}") for a, b, why in SIMPLE_FALSE if kb.qdim(a) != kb.qdim(b)]
            show = lambda p: f"{p[0]} and {p[1]}"
        else:
            pairs = [(txt, simple, cdim(d) == kb.qdim(simple), f"{txt.replace(chr(92) + 'times', 'x')} is {kb.dim_tex(cdim(d))}; {simple} is {kb.dim_tex(kb.qdim(simple))}")
                     for d, txt, simple in COMPOUND]
            trues = [(a, b, w) for a, b, t, w in pairs if t]
            falses = [(a, b, w) for a, b, t, w in pairs if not t]
            show = lambda p: f"{p[0].replace(chr(92) + 'times', '$' + chr(92) + 'times$').replace('^2', '$^2$')} and {p[1]}"
        n_true = 1 if var == "same" else 3
        if len(trues) < n_true or len(falses) < 4 - n_true:
            continue
        chosen_t = rng.sample(trues, n_true)
        chosen_f = rng.sample(falses, 4 - n_true)
        names = [p[0] for p in chosen_t + chosen_f] + [p[1] for p in chosen_t + chosen_f]
        if len(set(names)) < len(names) - 2:
            continue  # too much repetition of one quantity across options
        key_pairs = chosen_t if var == "same" else chosen_f
        opts = []
        for p in chosen_t:
            opts.append({"text": show(p), "is_key": var == "same", "error_id": None if var == "same" else "true_pair",
                         "why": f"Same dimensions: {p[2]}." if var == "same" else f"This pair does have the same dimensions ({p[2]}), so it is not the odd one."})
        for p in chosen_f:
            opts.append({"text": show(p), "is_key": var == "not_same", "error_id": None if var == "not_same" else "name_link",
                         "why": f"Different dimensions: {p[2]}." if var == "same" else f"Correct: {p[2]}."})
        rng.shuffle(opts)
        ki = next(i for i, o in enumerate(opts) if o["is_key"])
        ask = "which pair has the same dimensions" if var == "same" else "which pair does NOT have the same dimensions"
        alts = ["which pair does NOT have the same dimensions" if var == "same" else "which pair has the same dimensions",
                "which quantity is dimensionless", "which pair has the same SI unit name"]
        must_not = [{"id": "dims", "say": "the dimensions or SI units of any quantity", "patterns": [r"\[\s*M", r"\bM\s*\^", r"kg", r"\\text\{(N|J|W|Pa)"]}]
        steps = [{"say": "Write the dimensions of each quantity in every pair.", "answer_tex": "", "slips": []},
                 {"say": "Compare the powers of M, L and T.", "answer_tex": opts[ki]["text"], "slips": [{"value_tex": o["text"], "why": o["why"]} for o in opts if not o["is_key"]]}]
        brief = {"situation": "a short classroom check on dimensions; no story needed", "audience": "Class 11, NEET/JEE Main",
                 "write": "One sentence asking the question. The options are added by code; do not list the pairs, define the quantities or give any dimensions."}
        return problem("dim_equiv", var, ["PHY-UM-02"], lv, {"form": form, "true_pairs": n_true}, f"dim_equiv:{var}:{form}",
                       [], ask, alts, [], must_not, opts, ki, steps, brief,
                       "Compare the full dimensional formula of each quantity; familiar names or linked formulas do not make dimensions equal.",
                       "Matching quantities because their names or formulas look related.")
    return None
