"""Moves: what happened between two sides of an '=' in a chain, so the page can animate it with a tool written once.

The author writes nothing for a move. detect(prev, cur) compares the two written expressions and returns one of:

  substitute  cur is prev with some quantities replaced by their values (r1 -> v(r1)).
              {"kind": "substitute", "q": ["r1"], "ann": "r_1 = 2 r"}
  cancel      cur is prev with the same amount removed from top and bottom (F/F, pi r^2 / pi r^2).
              {"kind": "cancel", "q": [...], "ann": "\\frac{F}{F} = 1", "prev_tex": <prev with \\cancel{} on those factors>}

A move is only reported when it is exactly true: a substitution must rebuild cur from prev symbol for symbol, and a
cancel must leave cur's factors (as written) and remove factors whose product on top equals the product below.
Anything else (4/2 -> 2, expanding, rearranging) is no move yet; the next tools to add are 'compute' and 'flip'.
"""
import ast

import sympy as sp


def _is_v(n, M):
    return (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "v" and len(n.args) == 1
            and isinstance(n.args[0], ast.Name) and n.args[0].id in M.q)


# ---------------------------------------------------------------- substitute
def _substituted(prev, names):
    """prev with Name(q) -> v(q) for q in names (not inside an existing v())."""
    class T(ast.NodeTransformer):
        def visit_Call(self, n):
            return n if isinstance(n.func, ast.Name) and n.func.id == "v" else self.generic_visit(n)

        def visit_Name(self, n):
            if n.id in names:
                return ast.Call(func=ast.Name(id="v", ctx=ast.Load()), args=[ast.Name(id=n.id, ctx=ast.Load())], keywords=[])
            return n
    return T().visit(ast.parse(ast.unparse(prev), mode="eval").body)


def _substitute(prev, cur, M):
    in_cur = {n.args[0].id for n in ast.walk(cur) if _is_v(n, M)}
    in_prev_v = {n.args[0].id for n in ast.walk(prev) if _is_v(n, M)}
    in_prev = {n.id for n in ast.walk(prev) if isinstance(n, ast.Name) and n.id in M.q} - in_prev_v
    names = sorted(in_cur & in_prev)
    if not names or ast.dump(_substituted(prev, names)) != ast.dump(cur):
        return None
    return {"kind": "substitute", "q": names,
            "ann": r",\quad ".join(f"{M.meta[q]['sym']} = {M.value_tex(q)}" for q in names)}


# ---------------------------------------------------------------- cancel
def _factors(n, M, top=True, out=None):
    """The factors of a product/quotient as written: [{node, sub, top, key, val, tex, q}].
    key identifies a factor ('the same factor' means equal keys); val is its value, for checking a cancel.
    v(q) whose value is a plain product (4 pi r^2) splits into its factors (sub = index), so part of it can cancel."""
    out = [] if out is None else out
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mult):
        _factors(n.left, M, top, out)
        _factors(n.right, M, top, out)
    elif isinstance(n, ast.BinOp) and isinstance(n.op, ast.Div):
        _factors(n.left, M, top, out)
        _factors(n.right, M, not top, out)
    elif _is_v(n, M):
        q = n.args[0].id
        fs = M.value_factors(q)
        for i, f in enumerate(fs or [M.value(q)]):
            out.append({"node": n, "sub": i if fs else None, "top": top, "key": f, "val": f, "tex": sp.latex(f), "q": q})
    elif isinstance(n, ast.Name) and n.id in M.q:
        out.append({"node": n, "sub": None, "top": top, "key": sp.Symbol("<%s>" % n.id), "val": M.q[n.id],
                    "tex": M.meta[n.id]["sym"], "q": n.id})
    elif isinstance(n, ast.Constant) and n.value == 1:
        pass                                  # 1 on top of a fraction is not a factor
    else:
        e = M.parse(ast.unparse(n), "move")    # a number, pi, a plain letter, a power...: compared by value
        out.append({"node": n, "sub": None, "top": top, "key": e, "val": e, "tex": sp.latex(e), "q": None})
    return out


def _take(pool, key):
    for i, f in enumerate(pool):
        if f["key"] == key:
            return pool.pop(i)
    return None


def _cancel(prev, cur, M, printer):
    pf, cf = _factors(prev, M), _factors(cur, M)
    pool = {True: [f for f in pf if f["top"]], False: [f for f in pf if not f["top"]]}
    for f in cf:                               # everything in cur must come from the same side of prev
        if _take(pool[f["top"]], f["key"]) is None:
            return None
    removed = pool
    if not removed[True] or not removed[False]:
        return None
    num = sp.Mul(*[f["val"] for f in removed[True]])
    den = sp.Mul(*[f["val"] for f in removed[False]])
    if sp.simplify(num / den) != 1:
        return None
    marks = {}
    for f in removed[True] + removed[False]:
        if f["sub"] is None:
            marks[id(f["node"])] = None
        else:
            marks.setdefault(id(f["node"]), set()).add(f["sub"])
    side = lambda fs: " ".join(f["tex"] for f in fs)
    return {"kind": "cancel",
            "q": sorted({f["q"] for f in removed[True] + removed[False] if f["q"]}),
            "ann": r"\frac{%s}{%s} = 1" % (side(removed[True]), side(removed[False])),
            "prev_tex": printer.render(prev, marks)}


def detect(prev_src, cur_src, M, printer):
    prev = ast.parse(prev_src, mode="eval").body
    cur = ast.parse(cur_src, mode="eval").body
    return _substitute(prev, cur, M) or _cancel(prev, cur, M, printer)
