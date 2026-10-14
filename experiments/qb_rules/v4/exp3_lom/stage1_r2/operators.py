"""Executable error operators for the Laws of Motion construct map (Stage 1 revision, 2026-10-14).

Purpose: turn the construct map's "computable misconception" descriptions into precise, testable specifications. This
is NOT a question generator: there is no wording, no option assembly and no parameter construction for items. Each
CASE fixes one situation, a worked example with a key computed by hand (written in `hand`), the correct-answer
formula (`key`), the wrong-answer operators (`ops`, keyed by the construct map's misconception id, e.g. "18.1"), a
physical-validity predicate (`valid`) and a test sampler (`sample`) used only to measure how often an operator can be
told apart from the key and from the other operators.

test_operators.py checks every case and writes evidence/outputs/operators_report.json.
g = 10 m/s^2 throughout.
"""
import math

G = 10.0
sin, cos, tan, atan, sqrt, pi = math.sin, math.cos, math.tan, math.atan, math.sqrt, math.pi
R = math.radians


def U(rng, a, b):
    return rng.uniform(a, b)


CASES = []


def case(cid, skill, desc, params, hand, key, ops, valid, sample, unit, weak=None, op_units=None):
    """weak: {op id: reason} for operators that are inherently too close to the key to be used as a distractor.
    op_units: {op id: unit} when a wrong answer is reported in a different unit (a unit slip)."""
    CASES.append({"id": cid, "skill": skill, "desc": desc, "params": params, "hand": hand, "key": key, "ops": ops,
                  "valid": valid, "sample": sample, "unit": unit, "weak": weak or {}, "op_units": op_units or {}})


# LOM-02: body moving DOWN and slowing down at |a| on a cable: tension
case("C02", "LOM-02", "load moving down and slowing at |a|; cable tension", {"m": 50, "a": 2}, 600,
     lambda p: p["m"] * (G + p["a"]),
     {"02.1": lambda p: p["m"] * (G - p["a"])},
     lambda p: 0 < p["a"] < G, lambda r: {"m": U(r, 1, 100), "a": U(r, 0.5, 8)}, "N")

# LOM-03: (a) sliding block pulled horizontally with kinetic friction; (b) two perpendicular forces, smooth
case("C03a", "LOM-03", "block sliding on a rough floor pulled by F; acceleration", {"m": 4, "F": 30, "mu": 0.25}, 5,
     lambda p: (p["F"] - p["mu"] * p["m"] * G) / p["m"],
     {"03.0": lambda p: p["F"] / p["m"], "03.1": lambda p: (p["F"] - p["mu"] * p["m"] * G) / (p["m"] * G)},
     lambda p: p["F"] > p["mu"] * p["m"] * G, lambda r: {"m": U(r, 1, 20), "F": U(r, 5, 200), "mu": U(r, 0.1, 0.6)}, "m/s^2")
case("C03b", "LOM-03", "two forces at angle phi on a smooth floor; acceleration", {"m": 2, "F1": 6, "F2": 8, "phi": 90}, 5,
     lambda p: sqrt(p["F1"] ** 2 + p["F2"] ** 2 + 2 * p["F1"] * p["F2"] * cos(R(p["phi"]))) / p["m"],
     {"03.2": lambda p: (p["F1"] + p["F2"]) / p["m"]},
     lambda p: 10 < p["phi"] < 170, lambda r: {"m": U(r, 1, 10), "F1": U(r, 1, 50), "F2": U(r, 1, 50), "phi": U(r, 20, 160)}, "m/s^2")

# LOM-04: change of momentum
case("C04a", "LOM-04", "head-on rebound u -> v; |dp|", {"m": 0.5, "u": 10, "v": 6}, 8,
     lambda p: p["m"] * (p["u"] + p["v"]), {"04.0": lambda p: p["m"] * abs(p["u"] - p["v"])},
     lambda p: p["u"] > 0 and p["v"] > 0, lambda r: {"m": U(r, 0.05, 2), "u": U(r, 2, 30), "v": U(r, 1, 30)}, "kg m/s")
case("C04b", "LOM-04", "oblique bounce, same speed, alpha from the normal; |dp|", {"m": 0.2, "u": 10, "alpha": 60}, 2,
     lambda p: 2 * p["m"] * p["u"] * cos(R(p["alpha"])),
     {"04.1": lambda p: 2 * p["m"] * p["u"] * sin(R(p["alpha"])), "04.2": lambda p: p["m"] * p["u"] * cos(R(p["alpha"]))},
     lambda p: 5 < p["alpha"] < 85, lambda r: {"m": U(r, 0.05, 2), "u": U(r, 2, 30), "alpha": U(r, 10, 80)}, "kg m/s")
case("C04c", "LOM-04", "turn through theta at constant speed; |dp|", {"m": 1, "v": 4, "theta": 60}, 4,
     lambda p: 2 * p["m"] * p["v"] * sin(R(p["theta"]) / 2), {"04.3": lambda p: 2 * p["m"] * p["v"] * cos(R(p["theta"]) / 2)},
     lambda p: 0 < p["theta"] < 180, lambda r: {"m": U(r, 0.1, 5), "v": U(r, 1, 30), "theta": U(r, 20, 170)}, "kg m/s")

# LOM-05: average force in a rebound
case("C05", "LOM-05", "ball rebounds u -> v in time dt; average force", {"m": 0.2, "u": 20, "v": 10, "dt": 0.02}, 300,
     lambda p: p["m"] * (p["u"] + p["v"]) / p["dt"],
     {"05.0": lambda p: p["m"] * p["u"] / p["dt"], "05.1": lambda p: p["m"] * (p["u"] + p["v"]) * p["dt"], "05.3": lambda p: p["m"] * (p["u"] + p["v"])},
     lambda p: p["dt"] > 0, lambda r: {"m": U(r, 0.05, 1), "u": U(r, 2, 40), "v": U(r, 1, 30), "dt": U(r, 0.005, 0.2)}, "N",
     op_units={"05.1": "N s^2", "05.3": "N (the impulse value in kg m/s, labelled N)"})

# LOM-06: F-t graph: triangle 0..T1 peaking at Fmax, then constant -F2 from T1 to T2; final velocity from u
def _j(p):
    return p["Fmax"] * p["T1"] / 2 - p["F2"] * (p["T2"] - p["T1"])


case("C06", "LOM-06", "net-force-time graph (triangle then negative step); final velocity",
     {"m": 2, "u": 1, "Fmax": 10, "T1": 4, "F2": 4, "T2": 6}, 7,
     lambda p: p["u"] + _j(p) / p["m"],
     {"06.0": lambda p: p["u"] + p["Fmax"] * p["T2"] / p["m"],
      "06.1": lambda p: p["u"] + (p["Fmax"] * p["T1"] / 2 + p["F2"] * (p["T2"] - p["T1"])) / p["m"],
      "06.2": lambda p: p["u"] + (p["Fmax"] * p["T1"] - p["F2"] * (p["T2"] - p["T1"])) / p["m"],
      "06.3": lambda p: _j(p) / p["m"]},
     lambda p: p["T2"] > p["T1"] > 0 and p["u"] != 0,
     lambda r: {"m": U(r, 0.5, 10), "u": U(r, 0.5, 10), "Fmax": U(r, 2, 50), "T1": U(r, 1, 5), "F2": U(r, 1, 20), "T2": U(r, 5.5, 10)}, "m/s")

# LOM-07: p(t) = p0 + b t^n; force at t0  (p0 != 0 keeps 07.0 and 07.1 apart; with p0 = 0 they coincide)
case("C07", "LOM-07", "p(t) = p0 + b t^n; force at t0", {"p0": 4, "b": 3, "n": 2, "t0": 2}, 12,
     lambda p: p["n"] * p["b"] * p["t0"] ** (p["n"] - 1),
     {"07.0": lambda p: (p["p0"] + p["b"] * p["t0"] ** p["n"]) / p["t0"], "07.1": lambda p: p["b"] * p["t0"] ** (p["n"] - 1),
      "07.2": lambda p: p["p0"] + p["b"] * p["t0"] ** p["n"]},
     lambda p: p["n"] >= 2 and p["t0"] > 0,
     lambda r: {"p0": U(r, 1, 20), "b": U(r, 0.5, 5), "n": r.choice([2, 3]), "t0": U(r, 0.5, 5)}, "N")

# LOM-08: (a) bullets per minute; (b) water jet stopped by a wall; (c) sand on a belt at constant speed
case("C08a", "LOM-08", "N bullets per minute of mass m at v; average force", {"Nmin": 120, "m": 0.01, "v": 500}, 10,
     lambda p: p["Nmin"] / 60 * p["m"] * p["v"],
     {"08.0": lambda p: p["m"] * p["v"], "08.1": lambda p: p["Nmin"] * p["m"] * p["v"]},
     lambda p: p["Nmin"] > 0, lambda r: {"Nmin": U(r, 30, 900), "m": U(r, 0.002, 0.05), "v": U(r, 100, 900)}, "N")
case("C08b", "LOM-08", "water jet (rho, A, v) stopped by a wall; force", {"rho": 1000, "A": 0.002, "v": 10}, 200,
     lambda p: p["rho"] * p["A"] * p["v"] ** 2, {"08.2": lambda p: p["rho"] * p["A"] * p["v"]},
     lambda p: p["v"] > 0, lambda r: {"rho": 1000, "A": U(r, 1e-4, 5e-3), "v": U(r, 2, 30)}, "N")
case("C08c", "LOM-08", "sand falls at dm/dt on a belt kept at speed v; extra force", {"v": 2, "dmdt": 5}, 10,
     lambda p: p["v"] * p["dmdt"], {"08.3": lambda p: 0.5 * p["v"] * p["dmdt"]},
     lambda p: p["v"] > 0, lambda r: {"v": U(r, 0.5, 5), "dmdt": U(r, 0.5, 20)}, "N")

# LOM-09: force ratio in a collision
case("C09", "LOM-09", "truck (m1) hits car (m2); ratio of the forces they exert on each other", {"m1": 1000, "m2": 50}, 1,
     lambda p: 1.0, {"09.1": lambda p: p["m1"] / p["m2"]},
     lambda p: p["m1"] != p["m2"], lambda r: {"m1": U(r, 50, 5000), "m2": U(r, 50, 5000)}, "1")

# LOM-10: three blocks pushed on a rough floor (common mu_k, sliding); contact force between blocks 1 and 2
def _a10(p):
    return p["F"] / (p["m1"] + p["m2"] + p["m3"]) - p["mu"] * G


case("C10", "LOM-10", "blocks m1 (pushed), m2, m3 sliding, common mu_k; contact force m1-m2",
     {"m1": 2, "m2": 3, "m3": 5, "F": 60, "mu": 0.2}, 48,
     lambda p: (p["m2"] + p["m3"]) * (_a10(p) + p["mu"] * G),
     {"10.0": lambda p: p["F"], "10.1": lambda p: p["m1"] * _a10(p), "10.2": lambda p: (p["m2"] + p["m3"]) * _a10(p)},
     lambda p: _a10(p) > 0, lambda r: {"m1": U(r, 1, 10), "m2": U(r, 1, 10), "m3": U(r, 1, 10), "F": U(r, 20, 300), "mu": U(r, 0.05, 0.4)}, "N")

# LOM-11: (a) gun recoil; (b) third fragment; (c) moving body explodes
case("C11a", "LOM-11", "gun M fires bullet m at v; recoil speed", {"M": 4, "m": 0.02, "v": 400}, 2,
     lambda p: p["m"] * p["v"] / p["M"], {"11.0": lambda p: p["v"], "11.2": lambda p: p["m"] * p["v"] / (p["M"] + p["m"])},
     lambda p: p["M"] > p["m"], lambda r: {"M": U(r, 1, 10), "m": U(r, 0.005, 0.05), "v": U(r, 100, 900)}, "m/s",
     weak={"11.2": "with real gun and bullet masses (m << M) mv/(M+m) is within 1% of mv/M: not usable as a distractor"})
case("C11b", "LOM-11", "body at rest explodes; two fragments at right angles with p1, p2; third fragment's momentum", {"p1": 3, "p2": 4}, 5,
     lambda p: sqrt(p["p1"] ** 2 + p["p2"] ** 2), {"11.1": lambda p: p["p1"] + p["p2"]},
     lambda p: p["p1"] > 0 and p["p2"] > 0, lambda r: {"p1": U(r, 1, 50), "p2": U(r, 1, 50)}, "kg m/s")
case("C11c", "LOM-11", "body M0 moving at u explodes into two; m1 goes on at v1; velocity of the other", {"M0": 3, "u": 2, "m1": 1, "v1": 12}, -3,
     lambda p: (p["M0"] * p["u"] - p["m1"] * p["v1"]) / (p["M0"] - p["m1"]), {"11.3": lambda p: -p["m1"] * p["v1"] / (p["M0"] - p["m1"])},
     lambda p: p["M0"] > p["m1"] and p["u"] != 0, lambda r: {"M0": U(r, 2, 10), "u": U(r, 1, 10), "m1": U(r, 0.5, 1.8), "v1": U(r, 2, 30)}, "m/s")

# LOM-12: (a) load dropped vertically onto a moving cart; (b) person jumps off a moving trolley, v_rel relative to the trolley after the jump
case("C12a", "LOM-12", "load m dropped vertically onto cart M moving at u; new speed", {"M": 20, "u": 3, "m": 5}, 2.4,
     lambda p: p["M"] * p["u"] / (p["M"] + p["m"]), {"12.0": lambda p: p["u"]},
     lambda p: p["m"] > 0, lambda r: {"M": U(r, 5, 100), "u": U(r, 1, 10), "m": U(r, 1, 50)}, "m/s")
case("C12b", "LOM-12", "person m on trolley M, both at u; jumps with v_rel relative to the trolley (after); trolley velocity",
     {"M": 40, "m": 50, "u": 2, "vrel": -5}, 4.7777778,
     lambda p: p["u"] - p["m"] * p["vrel"] / (p["M"] + p["m"]),
     {"12.1": lambda p: ((p["M"] + p["m"]) * p["u"] - p["m"] * p["vrel"]) / p["M"],
      "12.2": lambda p: p["u"] - p["m"] * p["vrel"] / p["M"],
      "12.3": lambda p: (p["M"] * p["u"] - p["m"] * p["vrel"]) / (p["M"] + p["m"])},
     lambda p: p["vrel"] != 0, lambda r: {"M": U(r, 10, 100), "m": U(r, 30, 80), "u": U(r, 0.5, 5), "vrel": U(r, -8, -1)}, "m/s")

# LOM-13: two blocks joined by a string pulled by F on a smooth floor; system acceleration
case("C13", "LOM-13", "m1 (pulled) and m2 joined by a string, smooth; acceleration", {"m1": 2, "m2": 3, "F": 20}, 4,
     lambda p: p["F"] / (p["m1"] + p["m2"]),
     {"13.1": lambda p: (p["F"] + p["m2"] * p["F"] / (p["m1"] + p["m2"])) / (p["m1"] + p["m2"])},
     lambda p: True, lambda r: {"m1": U(r, 1, 10), "m2": U(r, 1, 10), "F": U(r, 5, 100)}, "m/s^2")

# LOM-15: (a) symmetric strings at alpha from the vertical; (b) Lami with unequal angles
case("C15a", "LOM-15", "weight W on two symmetric strings at alpha to the vertical; tension", {"W": 100, "alpha": 60}, 100,
     lambda p: p["W"] / (2 * cos(R(p["alpha"]))),
     {"15.0": lambda p: p["W"] / 2, "15.1": lambda p: p["W"] / (2 * sin(R(p["alpha"]))), "15.3": lambda p: p["W"] * cos(R(p["alpha"])) / 2},
     lambda p: 5 < p["alpha"] < 80, lambda r: {"W": U(r, 10, 500), "alpha": U(r, 10, 75)}, "N")
case("C15b", "LOM-15", "weight W on strings at a1, a2 to the vertical; tension in string 1", {"W": 100, "a1": 30, "a2": 60}, 86.602540,
     lambda p: p["W"] * sin(R(p["a2"])) / sin(R(p["a1"] + p["a2"])), {"15.2": lambda p: p["W"] * sin(R(p["a1"])) / sin(R(p["a1"] + p["a2"]))},
     lambda p: p["a1"] != p["a2"] and p["a1"] + p["a2"] < 170, lambda r: {"W": U(r, 10, 500), "a1": U(r, 10, 70), "a2": U(r, 10, 70)}, "N")

# LOM-16: three forces in equilibrium (F1 east, F2 north, F3 balancing); remove F1; resultant of the rest
case("C16", "LOM-16", "F1, F2 at right angles and F3 balancing them; F1 removed; resultant", {"F1": 6, "F2": 8}, 6,
     lambda p: p["F1"], {"16.0": lambda p: 0.0, "16.1": lambda p: p["F2"] + sqrt(p["F1"] ** 2 + p["F2"] ** 2)},
     lambda p: True, lambda r: {"F1": U(r, 1, 50), "F2": U(r, 1, 50)}, "N")

# LOM-17: block on a level floor, horizontal force F
case("C17a", "LOM-17", "F below mu_k mg: friction on the resting block", {"m": 5, "mus": 0.4, "muk": 0.3, "F": 12}, 12,
     lambda p: p["F"], {"17.0": lambda p: p["mus"] * p["m"] * G, "17.3": lambda p: 0.0},
     lambda p: p["F"] < p["muk"] * p["m"] * G and p["muk"] < p["mus"], lambda r: {"m": U(r, 1, 20), "mus": U(r, 0.3, 0.8), "muk": U(r, 0.1, 0.29), "F": U(r, 1, 30)}, "N")
case("C17b", "LOM-17", "mu_k mg < F < mu_s mg, block initially at rest: acceleration", {"m": 5, "mus": 0.4, "muk": 0.3, "F": 17}, 0,
     lambda p: 0.0, {"17.1": lambda p: (p["F"] - p["muk"] * p["m"] * G) / p["m"]},
     lambda p: p["muk"] * p["m"] * G < p["F"] < p["mus"] * p["m"] * G, lambda r: {"m": U(r, 1, 20), "mus": U(r, 0.3, 0.8), "muk": U(r, 0.1, 0.29), "F": U(r, 1, 150)}, "m/s^2")
case("C17c", "LOM-17", "F above mu_s mg: acceleration once sliding", {"m": 5, "mus": 0.4, "muk": 0.3, "F": 30}, 3,
     lambda p: (p["F"] - p["muk"] * p["m"] * G) / p["m"], {"17.2": lambda p: (p["F"] - p["mus"] * p["m"] * G) / p["m"]},
     lambda p: p["F"] > p["mus"] * p["m"] * G and p["muk"] < p["mus"], lambda r: {"m": U(r, 1, 20), "mus": U(r, 0.3, 0.8), "muk": U(r, 0.1, 0.29), "F": U(r, 10, 300)}, "N")

# LOM-18: (a) pull at theta above the horizontal; (b) block pressed on a wall by a horizontal force and held
case("C18a", "LOM-18", "pull F at theta above the horizontal; normal force", {"m": 10, "F": 50, "sin": 0.6, "cos": 0.8}, 70,
     lambda p: p["m"] * G - p["F"] * p["sin"],
     {"18.0": lambda p: p["m"] * G, "18.1": lambda p: p["m"] * G + p["F"] * p["sin"], "18.2": lambda p: p["m"] * G - p["F"] * p["cos"]},
     lambda p: p["F"] * p["sin"] < p["m"] * G,
     lambda r: (lambda t: {"m": U(r, 1, 30), "F": U(r, 5, 200), "sin": sin(t), "cos": cos(t)})(R(U(r, 10, 60))), "N")
case("C18b", "LOM-18", "block held against a wall by horizontal F; friction on it", {"m": 2, "F": 50, "mus": 0.5}, 20,
     lambda p: p["m"] * G, {"18.3": lambda p: p["mus"] * p["m"] * G, "18.4": lambda p: p["mus"] * p["F"]},
     lambda p: p["mus"] * p["F"] >= p["m"] * G, lambda r: {"m": U(r, 0.5, 10), "F": U(r, 10, 400), "mus": U(r, 0.2, 0.8)}, "N")

# LOM-19: least force to start a block, any angle
case("C19", "LOM-19", "least force to start a block (any angle); its size", {"m": 10, "mu": 0.4}, 37.139068,
     lambda p: p["mu"] * p["m"] * G / sqrt(1 + p["mu"] ** 2),
     {"19.0": lambda p: p["mu"] * p["m"] * G, "19.1": lambda p: p["mu"] * p["m"] * G / (cos(R(45)) + p["mu"] * sin(R(45))),
      "19.1b": lambda p: p["mu"] * p["m"] * G / (cos(atan(1 / p["mu"])) + p["mu"] * sin(atan(1 / p["mu"]))),
      "19.2": lambda p: p["mu"] * p["m"] * G / (1 + p["mu"] ** 2)},
     lambda p: 0 < p["mu"] < 1.5, lambda r: {"m": U(r, 1, 50), "mu": U(r, 0.1, 1.0)}, "N")

case("C19b", "LOM-19", "least force to start a block (any angle); its angle above the horizontal (degrees)", {"mu": 0.4}, 21.801409,
     lambda p: math.degrees(atan(p["mu"])), {"19.0": lambda p: 0.0, "19.1": lambda p: 45.0, "19.1b": lambda p: math.degrees(atan(1 / p["mu"]))},
     lambda p: 0.1 < p["mu"] < 1.5 and abs(p["mu"] - 1) > 0.1, lambda r: {"mu": U(r, 0.1, 1.4)}, "deg")

# LOM-20: stopping distance on a level floor
case("C20", "LOM-20", "sliding to rest from u; stopping distance", {"u": 10, "muk": 0.25, "mus": 0.4}, 20,
     lambda p: p["u"] ** 2 / (2 * p["muk"] * G),
     {"20.0": lambda p: p["u"] ** 2 / (2 * p["muk"]), "20.2": lambda p: p["u"] ** 2 / (p["muk"] * G), "20.3": lambda p: p["u"] ** 2 / (2 * p["mus"] * G)},
     lambda p: p["muk"] < p["mus"], lambda r: {"u": U(r, 2, 30), "muk": U(r, 0.1, 0.4), "mus": U(r, 0.41, 0.8)}, "m")

# LOM-21: (a) projected up a rough incline: distance up; (b) block resting on an incline: friction
def _up(p):
    return G * (p["sin"] + p["muk"] * p["cos"])


case("C21a", "LOM-21", "projected up a rough incline at u; distance travelled up", {"u": 8, "sin": 0.6, "cos": 0.8, "muk": 0.25}, 4,
     lambda p: p["u"] ** 2 / (2 * _up(p)),
     {"21.0": lambda p: p["u"] ** 2 / (2 * G * (p["sin"] - p["muk"] * p["cos"])),
      "21.1": lambda p: p["u"] ** 2 / (2 * (G * p["sin"] + p["muk"] * G)),
      "21.2": lambda p: p["u"] ** 2 / (2 * G * (p["cos"] + p["muk"] * p["sin"]))},
     lambda p: p["sin"] > p["muk"] * p["cos"],
     lambda r: (lambda t: {"u": U(r, 2, 20), "sin": sin(t), "cos": cos(t), "muk": U(r, 0.1, 0.5)})(R(U(r, 15, 60))), "m")
case("C21b", "LOM-21", "block at rest on an incline (tan theta < mu_s); friction", {"m": 2, "theta": 30, "mus": 0.7}, 10,
     lambda p: p["m"] * G * sin(R(p["theta"])), {"21.3": lambda p: p["mus"] * p["m"] * G * cos(R(p["theta"]))},
     lambda p: tan(R(p["theta"])) < p["mus"], lambda r: {"m": U(r, 0.5, 20), "theta": U(r, 5, 45), "mus": U(r, 0.2, 1.0)}, "N")

# LOM-22: largest acceleration of a truck without the box slipping
case("C22", "LOM-22", "box on a truck bed; largest truck acceleration without slipping", {"mus": 0.4, "muk": 0.3}, 4,
     lambda p: p["mus"] * G, {"22.1": lambda p: G / p["mus"], "22.1b": lambda p: p["mus"], "22.2": lambda p: p["muk"] * G},
     lambda p: p["muk"] < p["mus"], lambda r: {"mus": U(r, 0.2, 0.9), "muk": U(r, 0.1, 0.19)}, "m/s^2")

# LOM-24: two stacked blocks, smooth floor (top m, bottom M)
case("C24a", "LOM-24", "force on the lower block; largest F for common motion", {"m": 2, "M": 6, "mus": 0.3}, 24,
     lambda p: p["mus"] * (p["M"] + p["m"]) * G, {"24.0": lambda p: (p["mus"] * (p["m"] + p["M"]) * G / p["m"]) * (p["M"] + p["m"])},
     lambda p: True, lambda r: {"m": U(r, 0.5, 10), "M": U(r, 0.5, 20), "mus": U(r, 0.1, 0.8)}, "N")
case("C24b", "LOM-24", "force on the top block; largest F for common motion", {"m": 2, "M": 6, "mus": 0.3}, 8,
     lambda p: p["mus"] * p["m"] * G * (p["M"] + p["m"]) / p["M"], {"24.3": lambda p: p["mus"] * p["m"] * G},
     lambda p: True, lambda r: {"m": U(r, 0.5, 10), "M": U(r, 0.5, 20), "mus": U(r, 0.1, 0.8)}, "N")
case("C24c", "LOM-24", "lower block pulled above the limit; acceleration of the top block", {"m": 2, "M": 6, "mus": 0.3, "muk": 0.2, "F": 40}, 2,
     lambda p: p["muk"] * G, {"24.1": lambda p: p["F"] / (p["m"] + p["M"])},
     lambda p: p["F"] > p["mus"] * (p["M"] + p["m"]) * G and p["muk"] < p["mus"],
     lambda r: {"m": U(r, 0.5, 10), "M": U(r, 0.5, 20), "mus": U(r, 0.2, 0.8), "muk": U(r, 0.1, 0.19), "F": U(r, 10, 500)}, "m/s^2")

# LOM-25: m1 (front, pulled), m2, m3 joined by strings, common mu_k, sliding
def _a25(p):
    return p["F"] / (p["m1"] + p["m2"] + p["m3"]) - p["mu"] * G


case("C25a", "LOM-25", "tension in the string between m1 and m2", {"m1": 5, "m2": 3, "m3": 2, "F": 50, "mu": 0.1}, 25,
     lambda p: (p["m2"] + p["m3"]) * (_a25(p) + p["mu"] * G),
     {"25.0": lambda p: p["F"], "25.1": lambda p: p["m1"] * _a25(p), "25.2": lambda p: p["F"] * 2 / 3,
      "25.3": lambda p: (p["m2"] + p["m3"]) * p["F"] / (p["m1"] + p["m2"] + p["m3"])},
     lambda p: _a25(p) > 0, lambda r: {"m1": U(r, 1, 10), "m2": U(r, 1, 10), "m3": U(r, 1, 10), "F": U(r, 20, 300), "mu": U(r, 0.05, 0.4)}, "N",
     weak={"25.3": "with one common mu the tension F m_behind/M does not depend on friction, so ignoring friction gives the key: use 25.3 only for acceleration items"})
case("C25b", "LOM-25", "common acceleration of the train of blocks", {"m1": 5, "m2": 3, "m3": 2, "F": 50, "mu": 0.1}, 4,
     _a25, {"25.3": lambda p: p["F"] / (p["m1"] + p["m2"] + p["m3"])},
     lambda p: _a25(p) > 0, lambda r: {"m1": U(r, 1, 10), "m2": U(r, 1, 10), "m3": U(r, 1, 10), "F": U(r, 20, 300), "mu": U(r, 0.05, 0.4)}, "m/s^2")

# LOM-26: fixed light pulley
case("C26a", "LOM-26", "Atwood m1 < m2; acceleration", {"m1": 2, "m2": 3}, 2,
     lambda p: (p["m2"] - p["m1"]) * G / (p["m1"] + p["m2"]),
     {"26.1": lambda p: (p["m2"] - p["m1"]) * G / p["m2"], "26.2": lambda p: G},
     lambda p: p["m2"] > p["m1"], lambda r: {"m1": U(r, 0.5, 10), "m2": U(r, 0.6, 12)}, "m/s^2")
case("C26b", "LOM-26", "Atwood; string tension", {"m1": 2, "m2": 3}, 24,
     lambda p: 2 * p["m1"] * p["m2"] * G / (p["m1"] + p["m2"]), {"26.0": lambda p: p["m2"] * G},
     lambda p: p["m2"] > p["m1"], lambda r: {"m1": U(r, 0.5, 10), "m2": U(r, 0.6, 12)}, "N")
case("C26c", "LOM-26", "block m1 on a rough table, m2 hanging, held by static friction; acceleration", {"m1": 5, "m2": 2, "mus": 0.5, "muk": 0.3}, 0,
     lambda p: 0.0, {"26.3": lambda p: (p["m2"] - p["muk"] * p["m1"]) * G / (p["m1"] + p["m2"])},
     lambda p: p["m2"] <= p["mus"] * p["m1"] and p["muk"] < p["mus"],
     lambda r: {"m1": U(r, 1, 10), "m2": U(r, 0.2, 5), "mus": U(r, 0.3, 0.9), "muk": U(r, 0.1, 0.29)}, "m/s^2")
case("C26d", "LOM-26", "m1 on a smooth table, m2 hanging; force on the pulley", {"m1": 4, "m2": 1}, 11.313708,
     lambda p: sqrt(2) * p["m1"] * p["m2"] * G / (p["m1"] + p["m2"]),
     {"26.4": lambda p: p["m1"] * p["m2"] * G / (p["m1"] + p["m2"]), "26.4b": lambda p: 2 * p["m1"] * p["m2"] * G / (p["m1"] + p["m2"])},
     lambda p: True, lambda r: {"m1": U(r, 0.5, 10), "m2": U(r, 0.5, 10)}, "N")

# LOM-27: M on a movable pulley (string fixed to the ceiling), free end over a fixed pulley to hanging m; a of M (up +)
case("C27", "LOM-27", "M on a movable pulley, m on the free end; acceleration of M (upward +)", {"M": 4, "m": 3}, 1.25,
     lambda p: (2 * p["m"] - p["M"]) * G / (p["M"] + 4 * p["m"]),
     {"27.0": lambda p: (2 * p["m"] - p["M"]) * G / (p["M"] + 2 * p["m"]), "27.1": lambda p: (p["m"] - p["M"]) * G / (p["M"] + 2 * p["m"]),
      "27.2": lambda p: (2 * p["m"] - p["M"]) * G / (p["M"] + p["m"])},
     lambda p: abs(2 * p["m"] - p["M"]) > 0.1, lambda r: {"M": U(r, 0.5, 10), "m": U(r, 0.5, 10)}, "m/s^2")

# LOM-28: rope with mass
case("C28a", "LOM-28", "uniform rope (M_r, L) pulling a block m by F on a smooth floor; tension at x from the pulled end",
     {"Mr": 2, "L": 4, "m": 2, "F": 20, "x": 2}, 15,
     lambda p: p["F"] * (p["Mr"] * (1 - p["x"] / p["L"]) + p["m"]) / (p["Mr"] + p["m"]),
     {"28.0": lambda p: p["F"], "28.2": lambda p: p["F"] / 2},
     lambda p: 0 < p["x"] < p["L"], lambda r: (lambda L: {"Mr": U(r, 0.5, 5), "L": L, "m": U(r, 0.5, 10), "F": U(r, 5, 100), "x": U(r, 0.1, 0.9) * L})(U(r, 1, 10)), "N")
case("C28b", "LOM-28", "uniform hanging rope (M_r, L) with load m, at rest; tension at y below the top",
     {"Mr": 2, "L": 4, "m": 3, "y": 1}, 45,
     lambda p: (p["Mr"] * (p["L"] - p["y"]) / p["L"] + p["m"]) * G, {"28.1": lambda p: p["Mr"] * p["y"] / p["L"] * G},
     lambda p: 0 < p["y"] < p["L"], lambda r: (lambda L: {"Mr": U(r, 0.5, 5), "L": L, "m": U(r, 0, 10), "y": U(r, 0.1, 0.9) * L})(U(r, 1, 10)), "N")

# LOM-29: spring balance
case("C29a", "LOM-29", "light balance pulled by F at each end; reading", {"F": 20}, 20,
     lambda p: p["F"], {"29.0": lambda p: 2 * p["F"], "29.0b": lambda p: 0.0}, lambda p: p["F"] > 0, lambda r: {"F": U(r, 1, 100)}, "N")
case("C29b", "LOM-29", "mass m hung from a spring k; extension", {"m": 2, "k": 200}, 0.1,
     lambda p: p["m"] * G / p["k"], {"29.1": lambda p: p["m"] / p["k"]}, lambda p: p["k"] > 0, lambda r: {"m": U(r, 0.1, 5), "k": U(r, 20, 1000)}, "m")
case("C29c", "LOM-29", "spring scale holding m in a lift accelerating up at a; reading", {"m": 2, "a": 2}, 24,
     lambda p: p["m"] * (G + p["a"]), {"29.2": lambda p: p["m"] * G}, lambda p: p["a"] > 0, lambda r: {"m": U(r, 0.1, 10), "a": U(r, 0.5, 5)}, "N")

# LOM-30: m_top held by a string, m_low hung below it by a spring, at rest; string cut; acceleration of each just after
case("C30a", "LOM-30", "string above m_top cut; acceleration of m_top", {"mt": 2, "ml": 3}, 25,
     lambda p: G * (1 + p["ml"] / p["mt"]), {"30.0": lambda p: G},  # 30.1 and 30.3 give the same value g: merged into 30.0 in the revised card
     lambda p: p["mt"] > 0, lambda r: {"mt": U(r, 0.5, 10), "ml": U(r, 0.5, 10)}, "m/s^2")
case("C30b", "LOM-30", "string above m_top cut; acceleration of m_low", {"mt": 2, "ml": 3}, 0,
     lambda p: 0.0, {"30.0": lambda p: G, "30.2": lambda p: G}, lambda p: True, lambda r: {"mt": U(r, 0.5, 10), "ml": U(r, 0.5, 10)}, "m/s^2")

# LOM-31: weighing scale in a lift moving down and slowing at |a|
case("C31", "LOM-31", "person m on a scale; lift moving down, slowing at |a|; reading", {"m": 60, "a": 2}, 720,
     lambda p: p["m"] * (G + p["a"]),
     {"31.0": lambda p: p["m"] * (G - p["a"]), "31.1": lambda p: p["m"] * G, "31.2": lambda p: p["m"] * p["a"], "31.3": lambda p: p["m"] * (G + p["a"]) / G},
     lambda p: 0 < p["a"] < G, lambda r: {"m": U(r, 20, 100), "a": U(r, 0.5, 8)}, "N", op_units={"31.3": "kg"})

# LOM-32: accelerating frames
case("C32a", "LOM-32", "bob in a vehicle accelerating at a; tilt angle (degrees)", {"a": 5}, 26.565051,
     lambda p: math.degrees(atan(p["a"] / G)), {"32.1": lambda p: math.degrees(atan(G / p["a"]))},
     lambda p: 0 < p["a"] < 3 * G, lambda r: {"a": U(r, 0.5, 20)}, "deg")
case("C32b", "LOM-32", "bob m in a vehicle accelerating at a; tension", {"m": 1, "a": 5}, 11.180340,
     lambda p: p["m"] * sqrt(G ** 2 + p["a"] ** 2),
     {"32.2": lambda p: p["m"] * sqrt(G ** 2 + (2 * p["a"]) ** 2), "32.4": lambda p: p["m"] * G},
     lambda p: p["a"] > 0, lambda r: {"m": U(r, 0.1, 5), "a": U(r, 0.5, 20)}, "N")
case("C32c", "LOM-32", "object released from height h in a train accelerating at a; landing offset", {"h": 1.25, "a": 4}, 0.5,
     lambda p: p["a"] * p["h"] / G, {"32.3": lambda p: 0.0}, lambda p: p["a"] > 0, lambda r: {"h": U(r, 0.5, 2.5), "a": U(r, 0.5, 5)}, "m")

# LOM-34: horizontal circles
case("C34a", "LOM-34", "coin at r on a turntable; largest angular speed", {"r": 0.1, "mus": 0.4}, 6.3245553,
     lambda p: sqrt(p["mus"] * G / p["r"]), {"34.3": lambda p: p["mus"] * G / p["r"]},
     lambda p: p["r"] > 0, lambda r: {"r": U(r, 0.03, 0.3), "mus": U(r, 0.1, 0.8)}, "rad/s")
case("C34b", "LOM-34", "mass on a string, circle of diameter d given, speed v; tension", {"m": 0.5, "v": 4, "d": 2}, 8,
     lambda p: 2 * p["m"] * p["v"] ** 2 / p["d"], {"34.0": lambda p: 2 * p["m"] * p["v"] / p["d"], "34.1": lambda p: p["m"] * p["v"] ** 2 / p["d"]},
     lambda p: p["d"] > 0, lambda r: {"m": U(r, 0.1, 2), "v": U(r, 1, 10), "d": U(r, 0.5, 4)}, "N")
case("C34c", "LOM-34", "mass m at radius r turning at N rev/min; centripetal force", {"m": 0.2, "r": 0.5, "N": 60}, 3.9478418,
     lambda p: p["m"] * (2 * pi * p["N"] / 60) ** 2 * p["r"],
     {"34.2": lambda p: p["m"] * p["N"] ** 2 * p["r"], "34.2b": lambda p: p["m"] * (2 * pi * p["N"]) ** 2 * p["r"]},
     lambda p: p["N"] > 0, lambda r: {"m": U(r, 0.05, 2), "r": U(r, 0.1, 2), "N": U(r, 10, 300)}, "N")

# LOM-35: level road
case("C35", "LOM-35", "car on a level curve of radius r; largest safe speed", {"r": 40, "mus": 0.4}, 12.649111,
     lambda p: sqrt(p["mus"] * p["r"] * G), {"35.0": lambda p: p["mus"] * p["r"] * G, "35.3": lambda p: sqrt(2 * p["mus"] * p["r"] * G)},
     lambda p: p["r"] > 0, lambda r: {"r": U(r, 10, 300), "mus": U(r, 0.1, 0.9)}, "m/s")

# LOM-36: banked road
case("C36a", "LOM-36", "banked road, no friction needed; speed v0", {"r": 50, "tan": 0.75, "sin": 0.6}, 19.364917,
     lambda p: sqrt(p["r"] * G * p["tan"]), {"36.0": lambda p: sqrt(p["r"] * G * p["sin"])},
     lambda p: p["tan"] > 0, lambda r: (lambda t: {"r": U(r, 10, 300), "tan": tan(t), "sin": sin(t)})(R(U(r, 5, 40))), "m/s")
case("C36b", "LOM-36", "banked road with friction; largest safe speed", {"r": 50, "tan": 0.75, "mu": 0.25}, 24.806947,
     lambda p: sqrt(p["r"] * G * (p["tan"] + p["mu"]) / (1 - p["mu"] * p["tan"])),
     {"36.1": lambda p: sqrt(p["r"] * G * (p["tan"] + p["mu"]) / (1 + p["mu"] * p["tan"])),
      "36.1b": lambda p: sqrt(p["r"] * G * (p["tan"] - p["mu"]) / (1 - p["mu"] * p["tan"])) if p["tan"] > p["mu"] else float("nan")},
     lambda p: p["mu"] * p["tan"] < 1, lambda r: (lambda t: {"r": U(r, 10, 300), "tan": tan(t), "mu": U(r, 0.05, 0.5)})(R(U(r, 5, 40))), "m/s")
case("C36c", "LOM-36", "car of mass m at speed v0 on a banked road; normal force", {"m": 1000, "cos": 0.8}, 12500,
     lambda p: p["m"] * G / p["cos"], {"36.2": lambda p: p["m"] * G * p["cos"]},
     lambda p: 0 < p["cos"] < 1, lambda r: {"m": U(r, 500, 2000), "cos": cos(R(U(r, 5, 40)))}, "N")

# LOM-37: conical pendulum, string L at theta to the vertical
case("C37a", "LOM-37", "conical pendulum; period", {"L": 1, "theta": 60}, 1.4049629,
     lambda p: 2 * pi * sqrt(p["L"] * cos(R(p["theta"])) / G), {"37.2": lambda p: 2 * pi * sqrt(p["L"] / G)},
     lambda p: 0 < p["theta"] < 85, lambda r: {"L": U(r, 0.2, 3), "theta": U(r, 15, 75)}, "s")
case("C37b", "LOM-37", "conical pendulum; tension", {"m": 0.5, "theta": 60}, 10,
     lambda p: p["m"] * G / cos(R(p["theta"])), {"37.1": lambda p: p["m"] * G},
     lambda p: 0 < p["theta"] < 85, lambda r: {"m": U(r, 0.1, 2), "theta": U(r, 15, 75)}, "N")
case("C37c", "LOM-37", "conical pendulum; speed of the bob", {"L": 1, "theta": 60}, 3.8729833,
     lambda p: sqrt(G * p["L"] * sin(R(p["theta"])) * tan(R(p["theta"]))), {"37.0": lambda p: sqrt(G * p["L"] * tan(R(p["theta"])))},
     lambda p: 0 < p["theta"] < 85, lambda r: {"L": U(r, 0.2, 3), "theta": U(r, 15, 75)}, "m/s")
case("C37d", "LOM-37", "conical pendulum; cone angle from speed v and radius r (degrees)", {"v": sqrt(15), "r": sqrt(3) / 2}, 60,
     lambda p: math.degrees(atan(p["v"] ** 2 / (p["r"] * G))), {"37.3": lambda p: math.degrees(atan(p["r"] * G / p["v"] ** 2))},
     lambda p: p["r"] > 0, lambda r: {"v": U(r, 0.5, 6), "r": U(r, 0.1, 2)}, "deg")

# LOM-38: vertical circle and hump
case("C38a", "LOM-38", "stone on a string at the top of a vertical circle at v; tension", {"m": 1, "r": 1, "v": 5}, 15,
     lambda p: p["m"] * p["v"] ** 2 / p["r"] - p["m"] * G, {"38.0": lambda p: p["m"] * p["v"] ** 2 / p["r"] + p["m"] * G},
     lambda p: p["v"] ** 2 > G * p["r"], lambda r: {"m": U(r, 0.1, 2), "r": U(r, 0.3, 2), "v": U(r, 2, 10)}, "N")
case("C38b", "LOM-38", "least speed at the bottom to complete the circle (string)", {"r": 1}, 7.0710678,
     lambda p: sqrt(5 * G * p["r"]), {"38.2": lambda p: sqrt(4 * G * p["r"]), "38.2b": lambda p: sqrt(2 * G * p["r"])},
     lambda p: p["r"] > 0, lambda r: {"r": U(r, 0.2, 3)}, "m/s")
case("C38c", "LOM-38", "least speed at the top (string)", {"r": 1}, 3.1622777,
     lambda p: sqrt(G * p["r"]), {"38.1": lambda p: 0.0}, lambda p: p["r"] > 0, lambda r: {"r": U(r, 0.2, 3)}, "m/s")
case("C38d", "LOM-38", "car of mass m over a hump of radius r at v; normal force", {"m": 1000, "r": 20, "v": 10}, 5000,
     lambda p: p["m"] * (G - p["v"] ** 2 / p["r"]), {"38.3": lambda p: p["m"] * (G + p["v"] ** 2 / p["r"])},
     lambda p: p["v"] ** 2 < G * p["r"], lambda r: {"m": U(r, 500, 2000), "r": U(r, 10, 60), "v": U(r, 2, 20)}, "N")
