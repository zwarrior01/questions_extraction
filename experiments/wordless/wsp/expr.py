"""Equations for the wordless solver.

An equation is plain text written by the solving model, e.g. "F1/(pi*r1^2) = F2/(pi*r2^2)". It is parsed with
Python's ast (safe: names, numbers, + - * / ^ **, and a few functions) into a display tree (Node) that keeps the
author's order, and into sympy for solving. Every quantity name must be a declared quantity id.

Display tree -> LaTeX with the player's marks:
  [[id]] symbol      [[id:7]] value of id (flies from its chip)      {{k:tex}} keyed piece      <<k:tex>> folding group
Folding: each round evaluates every innermost node whose children are all numbers; the folded nodes are wrapped
<<gN: ...>> in that line and appear as {{gN: value}} in the next, so the player folds them visibly.
"""
import ast
import keyword
import re

import sympy as sp

from .numfmt import fmt, fmt_exact

FUNCS = {"sqrt", "cbrt", "sin", "cos", "tan", "asin", "acos", "atan", "exp", "ln", "log", "log10", "abs"}
RESERVED = FUNCS | {"pi"} | set(keyword.kwlist)        # names map to our own symbols, so N, E, S, e ... are fine


class EqError(Exception):
    def __init__(self, code, message, hint=""):
        super().__init__(message)
        self.code, self.message, self.hint = code, message, hint


def clean(text):
    t = (text or "").replace("^", "**").replace("×", "*").replace("·", "*").replace("⋅", "*").replace("−", "-").replace("÷", "/")
    t = t.replace("π", "pi").replace("√", "sqrt")
    return t


# ------------------------------------------------------------------ display tree
class Node:
    __slots__ = ("kind", "args", "value", "tex", "var", "key", "group", "name", "src", "rounded")

    def __init__(self, kind, args=(), value=None, tex=None, var=None, key=None, name=None, src=None):
        self.kind, self.args, self.value, self.tex, self.var, self.key = kind, list(args), value, tex, var, key
        self.group, self.name, self.src, self.rounded = None, name, src, False

    def copy(self):
        n = Node(self.kind, [a.copy() for a in self.args], self.value, self.tex, self.var, self.key, self.name, self.src)
        n.group, n.rounded = self.group, self.rounded
        return n

    def __repr__(self):
        return f"{self.kind}({self.name or self.var or self.value or ''}:{self.args})"


def num(value, tex=None, var=None, key=None):
    if tex is None:
        tex, r = fmt_exact(value)
        n = Node("num", value=value, tex=tex, var=var, key=key)
        n.rounded = r
        return n
    return Node("num", value=value, tex=tex, var=var, key=key)


# ------------------------------------------------------------------ parsing
def parse_side(text, ids, where):
    src = clean(text).strip()
    if not src:
        raise EqError("PARSE", f"{where}: one side of the equation is empty.")
    try:
        tree = ast.parse(src, mode="eval")
    except SyntaxError:
        hint = "Write * between every two factors (2*pi*r, not 2pi r or 2 pi r) and ** or ^ for powers."
        if re.search(r"\d\s*[A-Za-z(]|\)\s*[A-Za-z(\d]", src):
            hint = "Implicit multiplication is not allowed: write 2*pi*r, (a+b)*c, rho*g*h."
        raise EqError("PARSE", f"{where}: cannot read '{text}'.", hint)
    return to_node(tree.body, ids, where, src)


def to_node(t, ids, where, src):
    seg = lambda x: ast.get_source_segment(src, x) or ""
    if isinstance(t, ast.Constant) and isinstance(t.value, (int, float)) and not isinstance(t.value, bool):
        s = seg(t)
        v = sp.Rational(s) if re.match(r"^\d+(\.\d*)?([eE][+-]?\d+)?$", s) else sp.Rational(repr(t.value))
        n = num(v, tex=fmt_exact(v)[0])
        n.src = s
        return n
    if isinstance(t, ast.Name):
        if t.id in ids:
            return Node("sym", var=t.id, src=t.id)
        if t.id == "pi":
            return Node("const", name="pi", src="pi")
        raise EqError("UNKNOWN_SYMBOL", f"{where}: '{t.id}' is not a declared quantity.",
                      f"Declare '{t.id}' in quantities (given, constant, find or intermediate), or use one of: {', '.join(sorted(ids))}.")
    if isinstance(t, ast.BinOp):
        a, b = to_node(t.left, ids, where, src), to_node(t.right, ids, where, src)
        if isinstance(t.op, (ast.Add, ast.Sub)):
            sgn = 1 if isinstance(t.op, ast.Add) else -1
            terms = a.args if a.kind == "add" else [(1, a)]
            if a.kind == "add":
                terms = list(a.value)
            n = Node("add", src=seg(t))
            n.value = terms + [(sgn, b)]
            n.args = [x for _, x in n.value]
            return n
        if isinstance(t.op, ast.Mult):
            fa = a.args if a.kind == "mul" else [a]
            fb = b.args if b.kind == "mul" else [b]
            return Node("mul", fa + fb, src=seg(t))
        if isinstance(t.op, ast.Div):
            return Node("div", [a, b], src=seg(t))
        if isinstance(t.op, ast.Pow):
            return Node("pow", [a, b], src=seg(t))
        raise EqError("PARSE", f"{where}: the operator in '{seg(t)}' is not allowed.", "Use only + - * / and ^.")
    if isinstance(t, ast.UnaryOp):
        a = to_node(t.operand, ids, where, src)
        if isinstance(t.op, ast.USub):
            if a.kind == "num" and a.var is None:
                return num(-a.value, tex="-" + a.tex)
            return Node("neg", [a], src=seg(t))
        if isinstance(t.op, ast.UAdd):
            return a
    if isinstance(t, ast.Call) and isinstance(t.func, ast.Name):
        if t.func.id not in FUNCS:
            raise EqError("PARSE", f"{where}: unknown function '{t.func.id}'.", f"Allowed functions: {', '.join(sorted(FUNCS))}. log is base 10, ln is natural.")
        if len(t.args) != 1:
            raise EqError("PARSE", f"{where}: {t.func.id}() takes exactly one argument.")
        return Node("func", [to_node(t.args[0], ids, where, src)], name="log10" if t.func.id == "log" else t.func.id, src=seg(t))
    raise EqError("PARSE", f"{where}: cannot use '{seg(t)}' in an equation.", "Use quantity ids, numbers, + - * / ^, parentheses and sqrt/sin/cos/tan/exp/ln/log.")


def parse_equation(text, ids, where):
    t = clean(text)
    if t.count("=") != 1 or "==" in t:
        raise EqError("PARSE", f"{where}: an equation needs exactly one '=' ('{text}').", "Write one equation per step, e.g. 'F2 = m*g'.")
    l, r = t.split("=")
    return parse_side(l, ids, where), parse_side(r, ids, where)


# ------------------------------------------------------------------ Node <-> sympy
_SPF = {"sqrt": sp.sqrt, "cbrt": lambda x: sp.root(x, 3), "sin": sp.sin, "cos": sp.cos, "tan": sp.tan, "asin": sp.asin,
        "acos": sp.acos, "atan": sp.atan, "exp": sp.exp, "ln": sp.log, "log10": lambda x: sp.log(x, 10), "abs": sp.Abs}


def to_sympy(n, syms):
    k = n.kind
    if k == "num":
        return sp.sympify(n.value)
    if k == "sym":
        return syms[n.var]
    if k == "const":
        return sp.pi
    if k == "add":
        return sp.Add(*[s * to_sympy(x, syms) for s, x in n.value])
    if k == "mul":
        return sp.Mul(*[to_sympy(x, syms) for x in n.args])
    if k == "div":
        return to_sympy(n.args[0], syms) / to_sympy(n.args[1], syms)
    if k == "pow":
        return to_sympy(n.args[0], syms) ** to_sympy(n.args[1], syms)
    if k == "neg":
        return -to_sympy(n.args[0], syms)
    if k == "func":
        return _SPF[n.name](to_sympy(n.args[0], syms))
    raise ValueError(k)


def _has_sym(n):
    return n.kind == "sym" or any(_has_sym(a) for a in n.args)


def _flip(n):
    """negate a difference in place (x - y -> y - x), searching inside a product; False if there is none to turn"""
    if n.kind == "add" and sum(sg < 0 for sg, _ in n.value) * 2 >= len(n.value):
        n.value = sorted([(-sg, x) for sg, x in n.value], key=lambda t: t[0] < 0)
        n.args = [x for _, x in n.value]
        return True
    if n.kind == "mul":
        return any(_flip(a) for a in n.args)
    return False


def from_sympy(e, names):
    """sympy expression -> display Node (numerator / denominator split, sqrt for ^1/2)"""
    if e.is_Number:
        if e.is_Rational:
            return num(sp.Rational(e))
        return num(e, tex=fmt(float(e), 4))
    if e.is_Symbol:
        return Node("sym", var=names[e])
    if e == sp.pi:
        return Node("const", name="pi")
    if e.is_Add:
        terms = []
        for a in sp.Add.make_args(e):
            c, rest = a.as_coeff_Mul()
            if c.is_Number and c < 0:
                terms.append((-1, from_sympy(-a, names)))
            else:
                terms.append((1, from_sympy(a, names)))
        terms.sort(key=lambda t: t[0] < 0)                 # positive terms first
        n = Node("add")
        n.value = terms
        n.args = [x for _, x in terms]
        return n
    if e.is_Mul:
        c, rest = e.as_coeff_Mul()
        if c.is_Number and c < 0:
            # sympy orders symbols alphabetically: E = F(d' - d) comes back as F = -E/(d - d'). Turn a difference
            # round instead of showing the minus: F = E/(d' - d)
            pos = from_sympy(-e, names)
            if pos.kind == "div" and (_flip(pos.args[1]) or _flip(pos.args[0])):
                return pos
            if pos.kind == "mul" and any(_flip(a) for a in pos.args):
                return pos
            return Node("neg", [pos])
        numf, denf = [], []
        for f in sp.Mul.make_args(e):
            if f.is_Rational and not f.is_Integer:
                if f.p != 1:
                    numf.append(num(sp.Integer(f.p)))
                denf.append(num(sp.Integer(f.q)))
            elif f.is_Pow and f.exp.is_Number and f.exp < 0:
                b = f.base if f.exp == -1 else f.base ** (-f.exp)
                denf.append(from_sympy(b, names))
            else:
                numf.append(from_sympy(f, names))
        top = numf[0] if len(numf) == 1 else (Node("mul", numf) if numf else num(sp.Integer(1)))
        if not denf:
            return top
        bot = denf[0] if len(denf) == 1 else Node("mul", denf)
        return Node("div", [top, bot])
    if e.is_Pow:
        b, x = e.base, e.exp
        if x == sp.Rational(1, 2):
            return Node("func", [from_sympy(b, names)], name="sqrt")
        if x == sp.Rational(1, 3):
            return Node("func", [from_sympy(b, names)], name="cbrt")
        if x.is_Number and x < 0:
            return Node("div", [num(sp.Integer(1)), from_sympy(b ** (-x), names)])
        return Node("pow", [from_sympy(b, names), from_sympy(x, names)])
    if isinstance(e, sp.log):
        return Node("func", [from_sympy(e.args[0], names)], name="ln")
    if isinstance(e, sp.exp):
        return Node("func", [from_sympy(e.args[0], names)], name="exp")
    for name, f in (("sin", sp.sin), ("cos", sp.cos), ("tan", sp.tan), ("asin", sp.asin), ("acos", sp.acos), ("atan", sp.atan), ("abs", sp.Abs)):
        if isinstance(e, f):
            return Node("func", [from_sympy(e.args[0], names)], name=name)
    raise EqError("SOLVE_FORM", f"cannot display the expression {e}")


# ------------------------------------------------------------------ LaTeX with marks
def _br(s):
    return "{ " + s + " }"


def numberish(n):
    return n.kind in ("num", "const") or (n.kind in ("pow", "div") and numberish(n.args[0]))


def tex(n, top=True):
    """display tree -> LaTeX with [[ ]], {{ }}, << >> marks"""
    s = _tex(n)
    if n.group:
        s = f"<<{n.group}: {s} >>"
    return s


def _wrap(n):
    return r"\left( " + tex(n) + r" \right)"


def _negnum(n):
    """a negative number after a minus sign gets brackets: -(-2.05e-11), a - (-b)"""
    return n.kind == "num" and n.value is not None and float(n.value) < 0


def _tex(n):
    k = n.kind
    if k == "num":
        body = n.tex
        if n.var:
            body = f"[[{n.var}:{body}]]" if not n.key else f"(({n.var}:{body}))"
        if n.key:
            body = f"{{{{{n.key}:{body}}}}}"
        return body
    if k == "sym":
        return f"[[{n.var}]]"
    if k == "const":
        return "{{pi:\\pi}}"
    if k == "add":
        out = []
        for i, (sg, x) in enumerate(n.value):
            t = _wrap(x) if x.kind == "add" or (sg < 0 and x.kind == "neg") or (_negnum(x) and (i > 0 or sg < 0)) else tex(x)
            if i == 0:
                out.append(("-" if sg < 0 else "") + t)
            else:
                out.append((" - " if sg < 0 else " + ") + t)
        return "".join(out)
    if k == "mul":
        parts = []
        for i, x in enumerate(n.args):
            t = _wrap(x) if x.kind in ("add", "neg") or (x.kind == "num" and float(x.value) < 0 and i > 0) else tex(x)
            if i:
                sep = r" \times " if (numberish(x) or numberish(n.args[i - 1]) and x.kind == "num") else r"\,"
                if numberish(n.args[i - 1]) and numberish(x):
                    sep = r" \times "
                parts.append(sep)
            parts.append(t)
        return "".join(parts)
    if k == "div":
        return r"\dfrac" + _br(tex(n.args[0])) + _br(tex(n.args[1]))
    if k == "pow":
        b, x = n.args
        if x.kind == "num" and x.value == sp.Rational(1, 2):
            return r"\sqrt" + _br(tex(b))
        bt = _wrap(b) if (b.kind in ("add", "mul", "div", "neg", "pow", "func") or (b.kind == "num" and (float(b.value) < 0 or "\\times" in b.tex or "frac" in b.tex))) else tex(b)
        return bt + "^" + _br(tex(x))
    if k == "neg":
        a = n.args[0]
        return "-" + (_wrap(a) if a.kind in ("add",) or _negnum(a) else tex(a))
    if k == "func":
        a = tex(n.args[0])
        if n.name == "sqrt":
            return r"\sqrt" + _br(a)
        if n.name == "cbrt":
            return r"\sqrt[3]" + _br(a)
        if n.name == "exp":
            return "e^" + _br(a)
        if n.name == "abs":
            return r"\left| " + a + r" \right|"
        if n.name == "ln":
            return r"\ln\left( " + a + r" \right)"
        if n.name == "log10":
            return r"\log_{10}\left( " + a + r" \right)"
        return "\\" + n.name + r"\left( " + a + r" \right)"
    raise ValueError(k)


# ------------------------------------------------------------------ substitution and folding
def substitute(n, values):
    """replace known symbols by their values: values[id] = (exact or float value, tex)"""
    if n.kind == "sym" and n.var in values:
        v, t = values[n.var]
        return Node("num", value=v, tex=t, var=n.var)
    m = n.copy()
    m.args = [substitute(a, values) for a in n.args]
    if n.kind == "add":
        m.value = [(sg, a) for (sg, _), a in zip(n.value, m.args)]
    return m


def is_atom_num(n):
    return n.kind in ("num", "const")


def evaluate(n):
    k = n.kind
    if k == "num":
        return sp.sympify(n.value)
    if k == "const":
        return sp.pi
    vals = [evaluate(a) for a in n.args]
    if k == "add":
        return sp.Add(*[sg * v for (sg, _), v in zip(n.value, vals)])
    if k == "mul":
        return sp.Mul(*vals)
    if k == "div":
        return vals[0] / vals[1]
    if k == "pow":
        return vals[0] ** vals[1]
    if k == "neg":
        return -vals[0]
    if k == "func":
        return _SPF[n.name](vals[0])
    raise ValueError(k)


def exact_or_float(v):
    v = sp.nsimplify(v) if False else v
    if getattr(v, "is_Rational", False):
        return sp.Rational(v)
    return sp.Float(sp.N(v, 18), 18)


def fold_round(n, counter):
    """one folding round. Returns the new tree; marks folded nodes of n with .group (in place)."""
    if is_atom_num(n) and not (n.kind == "const"):
        return n
    if n.kind == "const":
        return n
    if all(is_atom_num(a) for a in n.args):
        if n.kind == "pow" and n.args[1].kind == "num" and n.args[1].value == 1:
            pass
        counter[0] += 1
        key = f"g{counter[0]}"
        n.group = key
        v = exact_or_float(evaluate(n))
        if getattr(v, "is_Rational", False):
            t, r = fmt_exact(v)
        else:
            t, r = fmt(v, 4), True
        out = Node("num", value=v, tex=t, key=key)
        out.rounded = r
        return out
    m = Node(n.kind, [fold_round(a, counter) for a in n.args], n.value, n.tex, n.var, n.key, n.name)
    if n.kind == "add":
        m.value = [(sg, a) for (sg, _), a in zip(n.value, m.args)]
    return m


def fold_all(tree, counter, max_rounds=8):
    """[t0, t1, ..., tn]: t0 is the substituted tree (groups marked), tn is a single number"""
    trees = [tree]
    cur = tree
    for _ in range(max_rounds):
        if cur.kind == "num":
            break
        cur = fold_round(cur, counter)
        trees.append(cur)
    if cur.kind != "num":
        raise EqError("FOLD", "the calculation did not reduce to a number")
    return trees


def any_rounded(n):
    if n.kind == "num":
        return bool(n.rounded)
    return any(any_rounded(a) for a in n.args)


# ------------------------------------------------------------------ units of an expression (pint)
def unit_of(n, units, Q_, where):
    """evaluate the dimensions of a display tree with pint. units[id] = pint Unit. Raises EqError naming the term."""
    from pint.errors import DimensionalityError
    k = n.kind
    if k == "num":
        return Q_(float(n.value) if n.value is not None else 1.0, "")
    if k == "const":
        return Q_(3.14159, "")
    if k == "sym":
        return Q_(1.0, units[n.var])
    if k == "add":
        qs = [(sg, unit_of(x, units, Q_, where), x) for sg, x in n.value]
        base = qs[0][1]
        for sg, q, x in qs[1:]:
            if q.dimensionality != base.dimensionality:
                raise EqError("UNITS_ADD", f"{where}: you add or subtract quantities with different units: "
                              f"'{qs[0][2].src or '?'}' is {pretty(base)} but '{x.src or '?'}' is {pretty(q)}.",
                              "Only quantities with the same units can be added. Check the term, a missing factor (g, rho ...) or a power.")
            fac = scale(q, base, Q_)
            if abs(fac - 1) > 1e-9:
                raise EqError("UNITS_SCALE", f"{where}: '{qs[0][2].src or '?'}' and '{x.src or '?'}' are the same kind of quantity but are "
                              f"worked in units of different size ({q.units:~P} is {fac:g} {base.units:~P}), so the numbers cannot be added.",
                              SCALE_HINT)
        return Q_(1.0, base.units)
    if k == "mul":
        q = Q_(1.0, "")
        for x in n.args:
            q = q * unit_of(x, units, Q_, where)
        return q
    if k == "div":
        return unit_of(n.args[0], units, Q_, where) / unit_of(n.args[1], units, Q_, where)
    if k == "pow":
        b = unit_of(n.args[0], units, Q_, where)
        e = unit_of(n.args[1], units, Q_, where)
        if not e.dimensionless:
            raise EqError("UNITS_POWER", f"{where}: the power in '{n.src}' has units ({pretty(e)}).", "A power must be a pure number.")
        const = not _has_sym(n.args[1])               # (1/3) is a number too, not only 3
        if not const and not b.dimensionless:
            raise EqError("UNITS_POWER", f"{where}: '{n.src}' raises a quantity with units to a variable power.", "Only numbers can be powers of quantities with units.")
        p = float(to_sympy(n.args[1], {})) if const else 1.0
        return Q_(1.0, b.units) ** p
    if k == "neg":
        return unit_of(n.args[0], units, Q_, where)
    if k == "func":
        a = unit_of(n.args[0], units, Q_, where)
        if n.name == "sqrt":
            return Q_(1.0, a.units) ** 0.5
        if n.name == "cbrt":
            return Q_(1.0, a.units) ** (1 / 3)
        if n.name == "abs":
            return a
        if not a.dimensionless:
            raise EqError("UNITS_FUNC", f"{where}: {n.name}() needs a pure number inside, but '{n.args[0].src}' has units {pretty(a)}.",
                          "The argument of sin, cos, exp, ln, log must have no units (check for a missing divisor).")
        return Q_(1.0, "")
    raise ValueError(k)


SCALE_HINT = ("Remove work_unit (the program works in SI and shows every answer in the find's own unit), or use "
              "\"unit_mode\": \"si\".")


def scale(a, b, Q_):
    """how many b-units one a-unit is (numeric coefficients ignored); 1 when the working units are coherent"""
    return Q_(1.0, a.units).to(b.units).magnitude


def pretty(q):
    d = q.dimensionality
    if not d:
        return "no units"
    try:
        return f"{q.to_base_units().units:~P}".replace("heatcal", "cal")
    except Exception:
        return str(d)
