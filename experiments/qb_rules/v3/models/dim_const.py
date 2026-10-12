"""DIM-CONST: dimensions of constants in a dimensionally correct relation (rules PHY-UM-14, PHY-UM-15). HELD OUT:
no v1/v2 item covered these rules, so this model tests whether the method transfers to a rule nobody tuned on.

Forms are combined with a left-hand quantity from the knowledge base, so structure varies, not only the numbers.
Tested knowledge (never stated): every added term has the dimensions of the left-hand side; the argument of exp,
sin or log is dimensionless. Distractors: treating that argument as dimensional, inverting the ratio, checking only
one term, ignoring the left-hand side's dimensions.
"""
from fractions import Fraction as F

import kb
from common import candidate, choose_distractors, assemble_options, problem

LHS = ["force", "energy", "speed", "pressure", "power", "momentum", "length"]
VARS = {"t": ("time", kb.dim(T=1)), "x": ("distance", kb.dim(L=1))}


def form_list(Qd):
    """Each form: (id, relation tex with {Q} and {v}, var, asked combination, dims of a, dims of b, level, rule, transcendental)."""
    T, L = kb.dim(T=1), kb.dim(L=1)
    out = []
    for v, vd in (("t", T), ("x", L)):
        out += [
            ("lin_quad", r"{Q} = a{v} + b{v}^2", v, "a/b", kb.dadd(Qd, kb.dscale(vd, -1)), kb.dadd(Qd, kb.dscale(vd, -2)), "L3", "PHY-UM-14", False),
            ("shift_recip", r"{Q} = \dfrac{{a}}{{b + {v}}}", v, "ab", kb.dadd(Qd, vd), vd, "L3", "PHY-UM-14", False),
            ("exp_decay", r"{Q} = a\,e^{{-b{v}}}", v, "ab", Qd, kb.dscale(vd, -1), "L3", "PHY-UM-15", True),
            ("sine", r"{Q} = a\sin(b{v})", v, "a/b", Qd, kb.dscale(vd, -1), "L3", "PHY-UM-15", True),
            ("quad_over", r"{Q} = \dfrac{{a - {v}^2}}{{b\,{w}}}", v, "a/b", kb.dscale(vd, 2), None, "L4", "PHY-UM-14", False),
        ]
    out.append(("wave", r"{Q} = a\sin(bx - ct)", "x", "c/b", Qd, None, "L3", "PHY-UM-15", True))
    return out


def combo(name, da, db):
    return {"a/b": kb.dadd(da, kb.dscale(db, -1)), "ab": kb.dadd(da, db), "b/a": kb.dadd(db, kb.dscale(da, -1)), "a": da, "b": db}[name]


def generate(rng, variant=None, level=None):
    for _ in range(300):
        q = rng.choice(LHS)
        Qd = kb.qdim(q)
        forms = form_list(Qd)
        f = rng.choice(forms)
        fid, rel, v, ask_c, da, db, lv, rule, trans = f
        if variant and fid != variant:
            continue
        if level and lv != level:
            continue
        out = _build(rng, q, Qd, f)
        if out:
            return out
    return None


def _build(rng, q, Qd, f):
    fid, rel, v, ask_c, da, db, lv, rule, trans = f
    vname, vd = VARS[v]
    qsym = kb.qsym(q)
    cands = []
    if fid == "quad_over":
        w = "t" if v == "x" else "x"
        wd = VARS[w][1]
        # [b w] = [v^2]/[Q]  ->  [b] = [v^2]/([Q][w])
        db = kb.dadd(kb.dadd(kb.dscale(vd, 2), kb.dscale(Qd, -1)), kb.dscale(wd, -1))
        rel_t = rel.replace("{Q}", qsym).replace("{v}", v).replace("{w}", w).replace("{{", "{").replace("}}", "}")
        key = combo("a/b", da, db)
        cands.append(candidate(combo("b/a", da, db), "inverted", "Worked out b/a instead of a/b.", 2))
        cands.append(candidate(kb.dadd(da, kb.dscale(kb.dadd(kb.dadd(kb.dscale(vd, 2), Qd), kb.dscale(wd, -1)), -1)), "q_upside", "Multiplied by the left-hand side instead of dividing when finding b.", 2))
        cands.append(candidate(kb.dadd(da, kb.dscale(kb.dadd(kb.dscale(vd, 2), kb.dscale(Qd, -1)), -1)), "forgot_w", f"Forgot the ${w}$ that multiplies b.", 2))
        extra = {"w": w}
        asked = "a/b"
    elif fid == "wave":
        rel_t = rel.replace("{Q}", qsym)
        key = kb.dim(L=1, T=-1)  # c/b
        cands.append(candidate(kb.dim(L=-1, T=1), "inverted", "Worked out b/c instead of c/b.", 2))
        cands.append(candidate(kb.dadd(Qd, kb.dim(T=-1)), "arg_dimensional", "Gave the argument (bx - ct) the dimensions of the left-hand side.", 3))
        cands.append(candidate(kb.dim(T=-1), "only_c", "Found the dimensions of c alone.", 1))
        cands.append(candidate(kb.dim(L=-1), "only_b", "Found the dimensions of b alone.", 1))
        cands.append(candidate(kb.dim(L=1, T=1), "sign", "Dropped the minus sign of a power.", 1))
        asked, extra = "c/b", {}
    else:
        rel_t = rel.replace("{Q}", qsym).replace("{v}", v).replace("{{", "{").replace("}}", "}")
        key = combo(ask_c, da, db)
        inv = {"a/b": "b/a", "ab": "a/b", "b/a": "a/b"}[ask_c]
        cands.append(candidate(combo(inv, da, db), "inverted", f"Worked out {inv} instead of {ask_c}.", 2))
        if trans:
            # treated the argument b*v as having the dimensions of Q
            db_wrong = kb.dadd(Qd, kb.dscale(vd, -1))
            cands.append(candidate(combo(ask_c, da, db_wrong), "arg_dimensional", "Gave the argument of the function the dimensions of the left-hand side; it must be dimensionless.", 3))
            cands.append(candidate(combo(ask_c, kb.ZERO, db), "lhs_ignored", "Took a as dimensionless (ignored the left-hand side).", 1))
        else:
            # checked only one term: assumed b has the dimensions of Q (or a has)
            cands.append(candidate(combo(ask_c, da, Qd), "one_term", "Gave b the dimensions of the left-hand side instead of making its term match.", 3))
            cands.append(candidate(combo(ask_c, Qd, db), "one_term_a", "Gave a the dimensions of the left-hand side instead of making its term match.", 2))
        cands.append(candidate(kb.dscale(key, -1), "all_signs", "Got every power with the wrong sign.", 1))
        other = "ab" if ask_c == "a/b" else "a/b"
        cands.append(candidate(combo(other, da, db), "ratio_product", f"Worked out {other} instead of {ask_c}.", 2))
        cands.append(candidate(kb.ZERO, "cancel", "Assumed the constants' dimensions cancel, leaving a dimensionless result.", 1))
        asked, extra = ask_c, {}
    if any(x != 0 for x in key[3:]) or all(x == 0 for x in key):
        return None
    ds = choose_distractors(key, cands, rng, same=lambda a, b: tuple(a) == tuple(b), tuple_valued=True,
                            require_any={"arg_dimensional", "one_term", "q_upside", "one_term_a"})
    if not ds:
        return None
    render = lambda d: f"${kb.dim_tex(d)}$"
    opts, ki = assemble_options(render(key), "Correct.", ds, render, rng)
    vars_text = {"t": "time", "x": "distance"}
    facts = [{"slot": "relation", "tex": f"${rel_t}$", "meaning": "the relation"},
             {"slot": "lhs", "tex": f"${qsym}$ is {'an' if q[0] in 'aeiou' else 'a'} {q}", "meaning": "the left-hand quantity"}]
    for s in sorted(set([v] + ([extra["w"]] if extra.get("w") else []) + (["x", "t"] if fid == "wave" else []))):
        facts.append({"slot": f"var_{s}", "tex": f"${s}$ is a {vars_text[s]}", "meaning": "a variable"})
    facts.append({"slot": "constants", "tex": "$a$, $b$" + (" and $c$" if fid == "wave" else "") + " are constants", "meaning": "the unknown constants"})
    facts.append({"slot": "combination", "tex": f"${asked}$", "meaning": "the combination of constants whose dimensions are asked"})
    must_state = [{"id": "correct_relation", "say": "that the relation is dimensionally correct", "any_of": ["dimensionally correct", "dimensionally consistent", "dimensionally homogeneous", "is correct", "valid"]}]
    must_not = [{"id": "principle", "say": "that each term has the same dimensions, or that the argument of a function is dimensionless",
                 "patterns": [r"dimensionless", r"same dimensions", r"each term", r"every term", r"homogeneity", r"argument", r"\[\s*M", r"\bM\s*\^"]}]
    steps = [{"say": "Each added term must have the dimensions of the left-hand side, and the argument of exp, sin or log has no dimensions.",
              "answer_tex": "", "slips": []},
             {"say": f"Find the dimensions of the constants, then of {asked}.", "answer_tex": kb.dim_tex(key), "slips": [{"value_tex": kb.dim_tex(c["value"]), "why": c["why"]} for c in ds]}]
    brief = {"situation": f"a relation proposed for the {q} of something that changes with {vars_text[v]}", "audience": "Class 11, NEET/JEE Main",
             "write": "One or two sentences: say that a dimensionally correct relation {relation} describes the quantity, define the symbols with the slots, then ask for the dimensions of {combination}. Do not explain dimensional analysis."}
    drivers = {"form": fid, "transcendental": trans, "combination": asked, "lhs": q}
    return problem("dim_const", fid, [rule], lv, drivers, f"dim_const:{fid}:{v}:{q}", facts,
                   f"the dimensions of {asked}", [f"the dimensions of a", f"the dimensions of {qsym}", f"the numerical value of {asked}"],
                   must_state, must_not, opts, ki, steps, brief,
                   "Added terms share the dimensions of the left-hand side; arguments of exponential, trigonometric and logarithmic functions are dimensionless.",
                   "Giving the argument of a function (or one constant) the dimensions of the left-hand side.")
