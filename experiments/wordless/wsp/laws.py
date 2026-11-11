"""Law catalogue and plan map: why each equation is used, and why in that order.

The solving model still writes its own equations (no formula library). This module only NAMES them and links them:

1. match: each solved step's equation is compared with the forms in laws/<subject>.json. A form matches when its
   quantities can be paired one to one with the step's (same kind of quantity) and the two equations are the same
   relation (checked numerically: any arrangement, any ids). The card then shows the law's name.
   No match: the model's own "law" name is used if it gave one (flagged LAW_NEW for a human to freeze into the
   catalogue), else the card stays unnamed (bookkeeping such as Pin = Pout + dP).
2. need tree: which step fills which unknown of which other step. Roots are the asked quantities; a step's children
   are the steps that give the unknowns its equation needs. This is the backward plan; the step numbers are the
   forward solving order.

  python -m wsp.laws report plan.json ...      names found, unnamed equations, tree shapes (the mining report)
"""
import json
import os
import random
import sys

import sympy as sp

from . import expr as X
from .units import UnitError, dims, parse_unit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_CAT = {}


def catalogue(subject):
    """subject -> list of (law_id, law, forms) with forms parsed once: (sympy lhs - rhs, {var: dims or None})"""
    subject = (subject or "").lower()
    if subject in _CAT:
        return _CAT[subject]
    path = os.path.join(ROOT, "laws", subject + ".json")
    out = []
    if os.path.exists(path):
        for lid, law in json.load(open(path))["laws"].items():
            vd = {v: (None if u == "*" else ("%" if u.strip() == "%" else dims(parse_unit(u)))) for v, u in law["vars"].items()}
            forms = []
            for f in law["forms"]:
                L, R = X.parse_equation(f, set(law["vars"]), f"law {lid}")
                used = set()
                _collect(L, used); _collect(R, used)
                syms = {v: sp.Symbol("t_" + v, real=True) for v in used}
                forms.append((X.to_sympy(L, syms), X.to_sympy(R, syms), {v: vd[v] for v in used}, syms))
            out.append((lid, law, forms))
    _CAT[subject] = out
    return out


def _collect(n, out):
    if n.kind == "sym":
        out.add(n.var)
    for a in n.args:
        _collect(a, out)


def _kind(q):
    if q["unit"].strip() == "%":
        return "%"
    return dims(q["u"])


def _fits(tk, qk):
    if tk is None:
        return qk != "%"
    if tk == "%":
        return qk == "%"
    return qk != "%" and tk == qk


def match_step(step, Q, syms, subject):
    """-> (law_id, law) whose form is the same relation as this step's equation, or None"""
    ids = set()
    _collect(step["L"], ids); _collect(step["R"], ids)
    ids = sorted(ids)
    kinds = {i: _kind(Q[i]) for i in ids}
    f = step["find"]
    sol = step["sympy"]                                   # the step solved for its find
    for lid, law, forms in catalogue(subject):
        for TL, TR, tv, tsyms in forms:
            if len(tv) != len(ids):
                continue
            tvars = sorted(tv, key=lambda v: sum(_fits(tv[v], kinds[i]) for i in ids))      # fewest choices first
            for m in _assign(tvars, tv, ids, kinds, {}):
                if _same(TL, TR, tsyms, m, syms, f, sol, [i for i in ids if i != f]):
                    return lid, law
    return None


def _assign(tvars, tv, ids, kinds, m):
    if len(m) == len(tvars):
        yield dict(m)
        return
    v = tvars[len(m)]
    taken = set(m.values())
    for i in ids:
        if i not in taken and _fits(tv[v], kinds[i]):
            m[v] = i
            yield from _assign(tvars, tv, ids, kinds, m)
            del m[v]


def _same(TL, TR, tsyms, m, syms, f, sol, others, trials=5):
    """the template (renamed by m) holds whenever the step's equation holds: put the step's own solution for its find
    into the template and test at random values of the other quantities"""
    sub = {tsyms[v]: syms[i] for v, i in m.items()}
    l, r = TL.subs(sub).subs(syms[f], sol), TR.subs(sub).subs(syms[f], sol)
    rng = random.Random(7)
    good = 0
    for _ in range(trials):
        vals = {syms[i]: sp.Rational(rng.randint(130, 370), 100) for i in others}
        try:
            a, b = complex(sp.N(l.subs(vals), 20)), complex(sp.N(r.subs(vals), 20))
        except (TypeError, ValueError, ZeroDivisionError):
            continue
        if any(z != z or abs(z) == float("inf") for z in (a, b)) or abs(a.imag) + abs(b.imag) > 1e-12 * (abs(a) + abs(b) + 1e-300):
            continue
        if abs(a - b) > 1e-9 * max(abs(a), abs(b), 1e-300):
            return False
        good += 1
    return good >= 2


def name_steps(steps, Q, syms, plan, R=None):
    """sets step['law'] = {'id', 'name', 'kind', 'new'} or None; warns LAW_NEW for a model-named law the catalogue lacks"""
    subject = plan.get("subject", "")
    for i, (s, ps) in enumerate(zip(steps, plan["steps"])):
        hit = None
        try:
            hit = match_step(s, Q, syms, subject)
        except (UnitError, X.EqError):
            hit = None
        if hit:
            s["law"] = {"id": hit[0], "name": hit[1]["name"], "kind": hit[1]["kind"], "new": False}
        elif ps.get("law"):
            s["law"] = {"id": None, "name": ps["law"], "kind": "law", "new": True}
            if R is not None:
                R.warn("LAW_NEW", f"steps[{i}] ({s['find']})", f"'{ps['law']}' ({s['equation']}) is not in laws/{subject or '?'}.json: "
                       "a human adds it (or a name it should match) to the catalogue.")
        else:
            s["law"] = None


def need_tree(steps, Q):
    """the backward plan. -> rows in display order (asked quantities first, then what each one needs, depth first):
    {'n': step number (1 = solved first), 'depth', 'via': the unknown this row fills in its parent (None for a root),
     'ref': True when the step is already shown higher up (only its number is repeated)}
    and per step: the unknowns its equation needs ('holes') and the steps it feeds ('feeds')"""
    by_find = {s["find"]: j for j, s in enumerate(steps)}
    holes, feeds = [], [[] for _ in steps]
    for j, s in enumerate(steps):
        ids = set()
        _collect(s["L"], ids); _collect(s["R"], ids)
        h = [i for i in sorted(ids, key=lambda i: by_find.get(i, -1)) if i != s["find"] and i in by_find]
        holes.append(h)
        for i in h:
            feeds[by_find[i]].append(j)
    roots = [j for j, s in enumerate(steps) if Q[s["find"]]["role"] == "find"]
    # a find that only feeds other finds (e.g. part (a) used again in (b)) is still a root: the question asks for it
    rows, seen = [], set()

    def walk(j, depth, via):
        if j in seen:
            rows.append({"n": j + 1, "depth": depth, "via": via, "ref": True})
            return
        seen.add(j)
        rows.append({"n": j + 1, "depth": depth, "via": via, "ref": False})
        for i in holes[j]:
            walk(by_find[i], depth + 1, i)

    for j in roots:
        if j not in seen:
            walk(j, 0, None)
    for j in range(len(steps)):                 # a step nothing asked for needs (should not happen): still shown
        if j not in seen:
            walk(j, 0, None)
    return rows, holes, feeds


def shape(steps, Q):
    """the pattern of a plan, for the mining report: chain / fan-in / shared / several asked"""
    rows, holes, feeds = need_tree(steps, Q)
    depth = max((r["depth"] for r in rows), default=0)
    tags = []
    if len(steps) == 1:
        tags.append("one formula")
    if depth >= 2:
        tags.append(f"chain {depth + 1}")
    if any(len(h) >= 2 for h in holes):
        tags.append("fan-in")
    if any(len(f) >= 2 for f in feeds):
        tags.append("shared")
    if sum(Q[s["find"]]["role"] == "find" for s in steps) >= 2:
        tags.append("several asked")
    names = [s["law"]["id"] for s in steps if s.get("law") and s["law"]["id"]]
    if len(names) != len(set(names)):
        tags.append("same law twice")
    return tags


def report(paths):
    from .cli import check
    from collections import Counter
    named, unnamed, shapes = Counter(), [], Counter()
    for p in paths:
        plan = json.load(open(p))
        R = check(plan)
        if not R.ok:
            print("ERR", plan.get("id"), [e["code"] for e in R.errors])
            continue
        steps, Q = R.model["steps"], R.model["Q"]
        for s in steps:
            if s.get("law") and not s["law"]["new"]:
                named[s["law"]["id"]] += 1
            else:
                unnamed.append((plan["id"], s["equation"], (s.get("law") or {}).get("name")))
        tags = shape(steps, Q)
        shapes.update(tags or ["two steps"])
        print(f"{plan['id']:12s} {' | '.join(tags):40s} " + "  ".join(f"{s['find']}:{(s.get('law') or {}).get('name') or '·'}" for s in steps))
    print("\nnamed:", dict(named.most_common()))
    print("unnamed (bookkeeping, or a law to add):")
    for u in unnamed:
        print("  ", *u)
    print("shapes:", dict(shapes.most_common()))


if __name__ == "__main__":
    if sys.argv[1] == "report":
        report(sys.argv[2:])
