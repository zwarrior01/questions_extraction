"""DIM-POWER: infer exponents of a power law from dimensions (rules PHY-UM-13 at L2, PHY-UM-16 at L3-L4).

Difficulty comes from the structure of the exponent system, not from length: a triangular system (each base
dimension fixes one exponent in turn) is L2-L3; a coupled system that needs simultaneous solution, fractional
exponents and less familiar quantities make it L4. Distractors are the exponent sets a student gets by making a named
mistake: a wrong dimension for one quantity (from the knowledge base), a sign slip in the time equation, inverting the
relation, or matching exponents to the wrong quantities.
"""
from fractions import Fraction as F
import itertools

import kb
from common import candidate, choose_distractors, assemble_options, problem, frac_tex

# Laws a Class 11 student may have memorised from later chapters: recalling them bypasses dimensional analysis,
# so they are used only for the L2 practice form (rule UM-13), never for L3-L4.
RECALLABLE = {"string_wave_speed", "string_frequency", "gas_sound_speed", "rod_sound_speed", "stokes_drag", "orbital_speed",
              "orbital_period", "spring_frequency", "free_fall_speed", "kinetic_pressure", "photon_energy", "terminal_speed"}
LETTERS = "abc"


def drivers(rel):
    tdim = kb.qdim(rel["target"])
    st, sol, blocks = kb.solve_exponents(tdim, [kb.qdim(f) for f in rel["factors"]])
    unfamiliar = sum(1 for q in [rel["target"]] + rel["factors"] if kb.Q[q][3] >= 2)
    return {"coupled_block": max(blocks), "fractional": any(x.denominator != 1 for x in sol), "unfamiliar_quantities": unfamiliar,
            "zero_exponent": any(x == 0 for x in sol), "n_factors": len(rel["factors"]), "recallable_law": rel["id"] in RECALLABLE}


def level_of(d):
    if d["coupled_block"] >= 3 and (d["fractional"] or d["unfamiliar_quantities"] >= 1):
        return "L4"
    if d["coupled_block"] == 1 and not d["fractional"] and d["unfamiliar_quantities"] == 0 and not d["zero_exponent"]:
        return "L2"
    return "L3"


def wrong_answers(rel):
    """Exponent tuples produced by named mistakes, each re-solved exactly."""
    tdim = kb.qdim(rel["target"])
    fdims = [kb.qdim(f) for f in rel["factors"]]
    _, key, _ = kb.solve_exponents(tdim, fdims)
    out = []
    for i, f in enumerate(rel["factors"]):
        for wd, why in kb.Q[f][4]:
            fd = list(fdims); fd[i] = wd
            st, sol, _ = kb.solve_exponents(tdim, fd)
            if st == "unique":
                out.append(candidate(sol, f"wrong_dim:{f}", f"{why[0].upper() + why[1:]}.", 3 if kb.Q[f][3] >= 2 else 2))
    for wd, why in kb.Q[rel["target"]][4]:
        st, sol, _ = kb.solve_exponents(wd, fdims)
        if st == "unique":
            out.append(candidate(sol, f"wrong_dim:{rel['target']}", f"{why[0].upper() + why[1:]} (on the left-hand side).", 2))
    ti = kb.BASE.index("T")
    if tdim[ti] != 0:
        td = list(tdim); td[ti] = -td[ti]
        st, sol, _ = kb.solve_exponents(tuple(td), fdims)
        if st == "unique":
            out.append(candidate(sol, "sign_T", "Wrote the time power of the left-hand side with the wrong sign.", 2))
    li = kb.BASE.index("L")
    if tdim[li] != 0:
        td = list(tdim); td[li] = -td[li]
        st, sol, _ = kb.solve_exponents(tuple(td), fdims)
        if st == "unique":
            out.append(candidate(sol, "sign_L", "Wrote the length power of the left-hand side with the wrong sign.", 1))
    out.append(candidate(tuple(-x for x in key), "inverted", "Inverted the relation (every exponent has the wrong sign).", 1))
    for i, j in itertools.combinations(range(len(key)), 2):
        if key[i] != key[j]:
            s = list(key); s[i], s[j] = s[j], s[i]
            out.append(candidate(tuple(s), f"swap:{i}{j}", "Solved correctly but matched the exponents to the wrong quantities.", 1))
    return key, out


def _tuple_tex(t, n):
    return ",\\ ".join(f"{LETTERS[i]} = {frac_tex(t[i])}" for i in range(n))


def generate(rng, variant=None, level=None, relation_id=None):
    rels = [r for r in kb.RELATIONS if len(r["factors"]) == 3]
    if relation_id:
        rels = [r for r in kb.RELATIONS if r["id"] == relation_id]
    rng.shuffle(rels)
    for rel in rels:
        d = drivers(rel)
        lv = level_of(d)
        if d["recallable_law"]:
            if lv != "L2":
                continue
        if level and lv != level:
            continue
        var = variant or ("drops_out" if d["zero_exponent"] and rng.random() < 0.5 else rng.choice(["exponents", "one_exponent"]))
        if var == "drops_out" and not d["zero_exponent"]:
            continue
        out = _build(rng, rel, d, lv, var)
        if out:
            return out
    return None


def _build(rng, rel, d, lv, var):
    key, cands = wrong_answers(rel)
    n = len(rel["factors"])
    syms = [kb.qsym(f) for f in rel["factors"]]
    tsym = kb.qsym(rel["target"])
    par = lambda s: f"({s})" if ("/" in s or " " in s) else s  # (\Delta p/l)^a, not \Delta p/l^a
    law = f"{tsym} = k\\,{''.join(f'{par(s)}^{{{LETTERS[i]}}}' for i, s in enumerate(syms))}"
    facts = [{"slot": "target", "tex": f"{rel['target']} ${tsym}$", "meaning": "the quantity that depends on the others"}]
    facts += [{"slot": f"q{i + 1}", "tex": f"{f} ${syms[i]}$", "meaning": f"a quantity it depends on"} for i, f in enumerate(rel["factors"])]
    facts.append({"slot": "law", "tex": f"${law}$, where $k$ is a dimensionless constant", "meaning": "the assumed power-law form"})
    rule = ["PHY-UM-13"] if lv == "L2" else ["PHY-UM-16"]
    dim_steps = [{"say": f"Write the dimensions of ${s}$ ({f}).", "answer_tex": kb.dim_tex(kb.qdim(f)),
                  "slips": [{"value_tex": kb.dim_tex(wd), "why": why} for wd, why in kb.Q[f][4]]}
                 for s, f in [(tsym, rel["target"])] + list(zip(syms, rel["factors"]))]
    eqs = []
    for bi, b in enumerate(kb.BASE):
        coeffs = [kb.qdim(f)[bi] for f in rel["factors"]]
        if any(c != 0 for c in coeffs) or kb.qdim(rel["target"])[bi] != 0:
            lhs = " + ".join(f"{frac_tex(c)}{LETTERS[i]}" for i, c in enumerate(coeffs) if c != 0) or "0"
            eqs.append(f"{b}:\\ {lhs} = {frac_tex(kb.qdim(rel['target'])[bi])}")
    steps = dim_steps + [{"say": "Equate the powers of each base dimension on both sides.", "answer_tex": ";\\quad ".join(eqs), "slips": []},
                         {"say": "Solve the equations.", "answer_tex": _tuple_tex(key, n), "slips": []}]
    must_state = [{"id": "power_law_form", "say": "the power-law form with a dimensionless constant (given in the law slot)", "any_of": []},
                  {"id": "only_these", "say": "that the quantity depends only on the listed quantities", "any_of": ["only on", "depends only", "only upon", "solely on", "nothing else"]}]
    must_not_state = [{"id": "dimensions", "say": "the dimensions or SI base units of any quantity",
                       "patterns": [r"\[\s*M", r"\bM\s*\^", r"\bL\s*\^", r"\bT\s*\^\s*\{?-", r"dimension(al)? formula", r"kg\s*\\?,?\s*m", r"\\text\{kg"]},
                      {"id": "law_name", "say": "the name or formula of the physical law (recalling it bypasses dimensional analysis)",
                       "patterns": [r"Stokes", r"Kepler", r"Poiseuille", r"Rayleigh", r"Taylor", r"Newton", r"affinity", r"\\sqrt"]},
                      {"id": "exponent_values", "say": "the value of any exponent", "patterns": [r"[abc]\s*=\s*-?\d", r"square root", r"squared", r"cube"]}]
    brief = {"situation": rel["context"], "audience": "Class 11, NEET/JEE Main",
             "write": "One or two sentences that set the situation, say that the target depends only on the listed quantities through {law}, then ask the question. Do not explain any physics."}
    tex_key = _tuple_tex(key, n)
    if var == "exponents":
        varies = lambda k, combo: all(len({k[i]} | {c["value"][i] for c in combo}) >= 2 for i in range(len(k)))
        ds = choose_distractors(key, cands, rng, same=lambda a, b: tuple(a) == tuple(b), tuple_valued=True, extra_ok=varies)
        if not ds:
            return None
        opts, ki = assemble_options(f"${tex_key}$", "Correct: equate the powers of M, L and T and solve.", ds, lambda v: f"${_tuple_tex(v, n)}$", rng)
        ask = f"the values of {', '.join(LETTERS[:n - 1])} and {LETTERS[n - 1]}"
        alts = ["the value of the constant k", f"the dimensions of {rel['target']}", "which quantity has no effect"]
        sig = f"dim_power:exponents:{rel['id']}"
    elif var == "one_exponent":
        # ask for the exponent that the most mistakes change (the most diagnostic one)
        idx = max(range(n), key=lambda i: sum(1 for c in cands if c["value"][i] != key[i]))
        sc = [dict(c, value=c["value"][idx]) for c in cands if c["value"][idx] != key[idx]]
        ds = choose_distractors(key[idx], sc, rng, same=lambda a, b: a == b, balance_rank=float)
        if not ds:
            return None
        opts, ki = assemble_options(f"${frac_tex(key[idx])}$", "Correct.", ds, lambda v: f"${frac_tex(v)}$", rng, order="sort",
                                    sort_key=lambda o: float(F(o["text"].strip("$").replace("\\tfrac{", "").replace("}{", "/").replace("}", ""))))
        ask = f"the value of the exponent {LETTERS[idx]} (the power of {rel['factors'][idx]})"
        alts = ["the value of the constant k", f"the value of the exponent {LETTERS[(idx + 1) % n]}", f"the dimensions of {rel['target']}"]
        sig = f"dim_power:one_exponent:{rel['id']}:{idx}"
    else:  # drops_out
        z = next(i for i in range(n) if key[i] == 0)
        names = [f"{f} (${s}$)" for f, s in zip(rel["factors"], syms)]
        texts = [names[z]] + [names[i] for i in range(n) if i != z] + [f"none: {rel['target']} depends on all three"]
        why = {names[z]: f"Correct: no other quantity contains M, so the power of {rel['factors'][z]} must be zero."}
        opts = [{"text": t, "is_key": t == names[z], "error_id": None if t == names[z] else ("assumed_all_appear" if t.startswith("none") else "wrong_factor"),
                 "why": why.get(t, "Assumed that every listed quantity must appear." if t.startswith("none") else "This quantity's power is not zero when the equations are solved.")}
                for t in texts]
        rng.shuffle(opts)
        ki = next(i for i, o in enumerate(opts) if o["is_key"])
        ask = f"which listed quantity the {rel['target']} cannot depend on"
        alts = [f"the values of a, b and c", "the value of the constant k", f"the dimensions of {rel['target']}"]
        sig = f"dim_power:drops_out:{rel['id']}"
        lv = "L3"
        rule = ["PHY-UM-16"]
    return problem("dim_power", var, rule, lv, d, sig, facts, ask, alts, must_state, must_not_state, opts, ki, steps, brief,
                   f"Equating powers of the base dimensions gives ${tex_key}$, so ${law.replace('k', 'k', 1)}$ becomes "
                   f"${tsym} = k\\,{''.join(f'{par(s)}^{{{frac_tex(key[i])}}}' for i, s in enumerate(syms) if key[i] != 0)}$; "
                   f"dimensional analysis cannot give the value of $k$.",
                   "Using the wrong dimensions for one quantity (for example taking a 'per unit length' quantity as a force) gives a different, wrong set of exponents.")
