"""SIGFIG: report a calculated result with the right precision (rule PHY-UM-05, extended to the arithmetic rules).

Product/quotient: as many significant figures as the least precise factor. Sum/difference: as many decimal places as
the least precise term. Mixed: a sum inside a product, so both rules apply in order (L3). The rules are the tested
knowledge and are never stated. Ambiguity is designed out instead of being explained away: no value or option is an
integer with trailing zeros, and no result sits on an exact rounding tie, so no convention needs stating.
"""
import re
from decimal import Decimal, ROUND_HALF_EVEN

from common import candidate, choose_distractors, assemble_options, problem

# (id, kind, result name, result symbol, relation tex, [(sym, name, unit, decimals, lo, hi)], result unit tex, situation)
SETUPS = [
    ("card_area", "product", "area of the card", "A", "A = lb", [("l", "length", "cm", 2, 8, 15), ("b", "breadth", "cm", 1, 2, 9)], r"\text{cm}^2",
     "the length of a card measured with a vernier calliper and its breadth with a metre scale"),
    ("trolley_speed", "product", "average speed", "v", "v = d/t", [("d", "distance", "m", 2, 1, 4), ("t", "time", "s", 1, 1, 9)], r"\text{m s}^{-1}",
     "a trolley's run measured with a tape and a hand-held stopwatch"),
    ("stone_density", "product", "density of the pebble", r"\rho", r"\rho = m/V", [("m", "mass", "g", 2, 20, 60), ("V", "volume", r"cm^3", 1, 8, 25)], r"\text{g cm}^{-3}",
     "a pebble weighed on a balance and its volume found by displacement in a measuring cylinder"),
    ("block_volume", "product", "volume of the block", "V", "V = lbh", [("l", "length", "cm", 2, 5, 9), ("b", "breadth", "cm", 2, 2, 5), ("h", "height", "cm", 1, 1, 3)], r"\text{cm}^3",
     "a wooden block measured with a vernier calliper and a ruler"),
    # sums: a large reading plus small readings with FEW significant figures but MANY decimal places, so the
    # significant-figure rule and the decimal-place rule give different answers (otherwise the item tests nothing)
    ("rod_assembly", "sum", "total length of the assembly", "L", "L = l_1 + l_2 + l_3",
     [("l_1", "length of the rod", "cm", 1, 10, 30), ("l_2", "length of the end cap", "cm", 2, 0.11, 0.99), ("l_3", "thickness of the washer", "cm", 3, 0.011, 0.099)], r"\text{cm}",
     "a rod with an end cap and a thin washer, measured with a metre scale, a vernier calliper and a screw gauge"),
    ("lab_mass", "sum", "total mass", "M", "M = m_1 + m_2 + m_3",
     [("m_1", "mass of the beaker", "g", 1, 40, 90), ("m_2", "mass of the salt", "g", 2, 0.11, 0.99), ("m_3", "mass of the dye", "g", 3, 0.011, 0.099)], r"\text{g}",
     "a beaker, some salt and a pinch of dye weighed on three balances of different precision"),
    ("trimmed_rod", "sum", "length left after trimming", "x", "x = l_1 - l_2 - l_3",
     [("l_1", "original length of the rod", "cm", 1, 40, 90), ("l_2", "length cut from one end", "cm", 2, 0.11, 0.99), ("l_3", "width of the saw cut", "cm", 3, 0.011, 0.099)], r"\text{cm}",
     "a rod trimmed at one end with a saw"),
    ("frame_area", "mixed", "total area of the two strips", "A", "A = (l_1 + l_2)\\,w", [("l_1", "length of the first strip", "cm", 2, 10, 25), ("l_2", "length of the second strip", "cm", 1, 10, 25), ("w", "width of the strips", "cm", 2, 1, 4)], r"\text{cm}^2",
     "two strips of tape laid end to end; their total area"),
]


def sf(d: Decimal):
    t = d.normalize()
    digits = str(abs(d)).replace(".", "").lstrip("0")
    return len(digits)


def round_sf(x: Decimal, n):
    return x.quantize(Decimal(1).scaleb(x.adjusted() - n + 1), rounding=ROUND_HALF_EVEN)


def round_dp(x: Decimal, n):
    return x.quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_EVEN)


def is_tie(x: Decimal, exp):
    """True if x lies exactly half-way at the digit 10^exp (a rounding convention would matter)."""
    r = (x / Decimal(1).scaleb(exp)) % 1
    return r == Decimal("0.5")


def ambiguous(d: Decimal):
    s = format(d, "f")
    return "." not in s and s.endswith("0")


def shown(d: Decimal):
    return format(d, "f")


def generate(rng, variant=None, level=None):
    for _ in range(400):
        st = rng.choice(SETUPS)
        sid, kind, rname, rsym, rel, vs, runit, situation = st
        if variant and kind != variant:
            continue
        lv = {"product": "L2", "sum": "L2", "mixed": "L3"}[kind]
        if level and lv != level:
            continue
        vals = []
        for sym, name, unit, dec, lo, hi in vs:
            n = rng.randint(round(lo * 10 ** dec), round(hi * 10 ** dec))
            if n % 10 == 0 and dec == 0:
                n += rng.randint(1, 9)  # no integer with a trailing zero
            vals.append(Decimal(n).scaleb(-dec))
        out = _build(rng, st, vals, lv)
        if out:
            return out
    return None


def _build(rng, st, vals, lv):
    sid, kind, rname, rsym, rel, vs, runit, situation = st
    if kind == "product":
        exact = vals[0]
        if "/" in rel:
            exact = vals[0] / vals[1]
        else:
            for v in vals[1:]:
                exact *= v
        n = min(sf(v) for v in vals)
        if is_tie(exact, exact.adjusted() - n + 1):
            return None
        key = round_sf(exact, n)
        mostp = max(sf(v) for v in vals)
        mind = min(-v.as_tuple().exponent for v in vals)
        cands = [candidate(round_sf(exact, mostp), "most_precise", "Kept as many significant figures as the MOST precise measurement.", 3),
                 candidate(round_dp(exact, mind), "decimal_rule", "Used the decimal-place rule, which applies to sums and differences, not products.", 2),
                 candidate(round_sf(exact, n + 1), "one_extra", "Kept one significant figure too many.", 2),
                 candidate(round_sf(exact, max(1, n - 1)), "one_fewer", "Kept one significant figure too few.", 1),
                 candidate(exact.normalize() if sf(exact.normalize()) <= 7 else round_sf(exact, 7), "calculator", "Copied the calculator display without rounding.", 2)]
        require = {"most_precise", "calculator", "one_extra"}
    elif kind == "sum":
        signs = [1] + [1 if op == "+" else -1 for op in re.findall(r"[+-]", rel.split("=")[1])]
        exact = sum(s * v for s, v in zip(signs, vals))
        d = min(-v.as_tuple().exponent for v in vals)
        if is_tie(exact, -d):
            return None
        key = round_dp(exact, d)
        n = min(sf(v) for v in vals)
        cands = [candidate(round_sf(exact, n), "sf_rule", "Used the significant-figure rule, which applies to products, not sums.", 3),
                 candidate(round_dp(exact, max(-v.as_tuple().exponent for v in vals)), "most_precise", "Kept the decimal places of the MOST precise term.", 2),
                 candidate(exact, "calculator", "Added without rounding.", 2),
                 candidate(round_dp(exact, d + 1), "one_extra", "Kept one decimal place too many.", 1)]
        require = {"sf_rule", "most_precise", "calculator"}
    else:  # mixed: (l1 + l2) * w
        s_exact = vals[0] + vals[1]
        d = min(-v.as_tuple().exponent for v in vals[:2])
        if is_tie(s_exact, -d):
            return None
        s_round = round_dp(s_exact, d)
        exact = s_round * vals[2]
        n = min(sf(s_round), sf(vals[2]))
        if is_tie(exact, exact.adjusted() - n + 1):
            return None
        key = round_sf(exact, n)
        if round_sf(s_exact * vals[2], n) != key:
            return None  # rounding the sum first or last must not change the answer
        n_wrong = min(sf(v) for v in vals)  # applied the s.f. rule to every input
        cands = [candidate(round_sf(s_exact * vals[2], n_wrong), "sf_everywhere", "Applied the significant-figure rule to the sum as well, using the least precise input.", 3),
                 candidate(round_sf(s_exact * vals[2], max(sf(v) for v in vals)), "most_precise", "Kept as many significant figures as the most precise input.", 2),
                 candidate((s_exact * vals[2]).normalize(), "calculator", "Copied the calculator display.", 2),
                 candidate(round_sf(exact, n + 1), "one_extra", "Kept one significant figure too many.", 1)]
        require = {"sf_everywhere", "most_precise"}
    if ambiguous(key):
        return None
    cands = [c for c in cands if not ambiguous(c["value"])]
    # the key may not be the shortest or longest option ('pick the shortest number' would find it)
    ds = choose_distractors(key, cands, rng, same=lambda a, b: shown(a) == shown(b), require_any=require, balance_rank=lambda v: len(shown(v).replace(".", "").lstrip("0")))
    if not ds:
        return None
    render = lambda v: f"${shown(v)}\\ {runit}$"
    opts, ki = assemble_options(render(key), "Correct.", ds, render, rng, order="sort", sort_key=lambda o: (len(o["text"]), o["text"]))
    rng.shuffle(opts)  # same value at different precisions: sorting by size would group them; shuffle instead
    ki = next(i for i, o in enumerate(opts) if o["is_key"])
    facts = [{"slot": f"m{i + 1}", "tex": f"${s} = {shown(v)}\\ \\text{{{u}}}$" if "^" not in u else f"${s} = {shown(v)}\\ \\text{{{u.split('^')[0]}}}^{u.split('^')[1]}$",
              "meaning": name} for i, ((s, name, u, _, _, _), v) in enumerate(zip(vs, vals))]
    facts.append({"slot": "relation", "tex": f"${rel}$", "meaning": "how the result is calculated"})
    must_state = [{"id": "sig_figs", "say": "that the result must be reported with the correct number of significant figures / correct precision",
                   "any_of": ["significant figure", "correct precision", "appropriate precision", "correct number of digits", "significant digits"]}]
    must_not = [{"id": "rule", "say": "the significant-figure or decimal-place rules",
                 "patterns": [r"least (number of )?significant", r"fewest", r"least precise", r"decimal places? (as|of) the", r"same number of decimal", r"least number of decimal",
                              r"as many significant", r"rule"]}]
    steps = [{"say": "Calculate the result.", "answer_tex": shown(round_sf(exact, 6)), "slips": []},
             {"say": "Decide the precision: significant figures for products and quotients, decimal places for sums and differences.", "answer_tex": shown(key), "slips": [{"value_tex": shown(c["value"]), "why": c["why"]} for c in ds]}]
    brief = {"situation": situation, "audience": "Class 11, NEET/JEE Main",
             "write": "Two sentences: the measurements, how the result is calculated ({relation}), then ask for the result reported with the correct number of significant figures. Never state any rule about significant figures or decimal places."}
    drivers = {"operation": kind, "inputs": len(vals), "two_rules_in_sequence": kind == "mixed"}
    return problem("sigfig", kind, ["PHY-UM-05"], lv, drivers, f"sigfig:{kind}:{sid}", facts, f"the {rname}, reported with the correct number of significant figures",
                   [f"the number of significant figures in {vs[0][1]}", f"the {rname} rounded to two decimal places", f"the percentage error in the {rname}"],
                   must_state, must_not, opts, ki, steps, brief,
                   "Products and quotients keep the significant figures of the least precise factor; sums and differences keep the decimal places of the least precise term.",
                   "Using the significant-figure rule for a sum, or the decimal-place rule for a product.")
