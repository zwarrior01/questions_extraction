"""Build and check solution specs (schema qx-solution 3.0).

    PY=~/manim-test/.venv/bin/python          # any Python 3 with sympy
    $PY tools/solspec.py build SECA_Q003       # questions/SECA_Q003.json -> frontend/solution/data/SECA_Q003.json (only if every check passes)
    $PY tools/solspec.py build --all
    $PY tools/solspec.py check ../../frontend/solution/data/SECA_Q003.json      # re-check a built spec; fails if 'computed' is stale
    $PY tools/solspec.py graph ../../frontend/solution/fixtures/stress_strain_ok.json  # labelled-point check for a stress-strain graph

The author writes quantities and steps. The build derives the rest and proves it (each failure names the field):
  1. schema       the JSON matches schema/solution.schema.json
  2. math         every quantity parses; the answer is a number; the keyed option equals it and no other option does;
                  a ratio option 'a:b' has value a/b; every wrong option says why it is wrong
  3. steps        every line is an 'eq' chain (proved, and its TeX RENDERED from it, so the screen shows what was
                  proved) or hand TeX with 'holds' (proved); every \\q{}/\\v{} link names a quantity
  4. derived      Given (from the given quantities), Find and the answer line (from math.answer and the keyed option),
                  the right 'think first' option (from the two quantities), and the figure at each step
  5. no leak      no answer phrase and no line whose value is the answer before the step marked reveals_answer
                  (exactly one); check steps come after it; answer labels in the figure appear only from it on
  6. figure       drawn sizes come from the quantities (computed here, never typed); a graph passes the labelled-point rules
  7. tex          braces balance and there is no stray $ (KaTeX rendering is checked in the browser test)
"""
import ast
import hashlib
import json
import math
import os
import random
import re
import sys

import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moves  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCHEMA = os.path.join(ROOT, "schema", "solution.schema.json")
with open(os.path.join(ROOT, "explain_tools", "maths.json")) as _fh:
    MATHS_FORMAT = json.load(_fh)["schema"]   # a numerical line {maths: ...} uses the maths tool's format
QDIR = os.path.join(ROOT, "questions")
PAGE = os.path.join(os.path.dirname(os.path.dirname(ROOT)), "frontend", "solution")   # the page, served like frontend/notes
DIST = os.path.join(PAGE, "data")
BUILD_VERSION = "solspec-3.0"

# compare_wires drawing constants (SVG units). Only the build turns quantities into sizes.
WIRE_MAX_W, WIRE_MIN_W = 24.0, 5.0
WIRE_MAX_LEN = 104.0
XSEC_MAX_R, XSEC_MIN_R = 30.0, 5.0
DOTS_MAX = 12
LABEL_LAYERS = {"L", "r", "F", "A", "stress"}     # a wire label key is the layer that shows it


class Report:
    def __init__(self, name):
        self.name, self.errors, self.notes = name, [], []

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def note(self, msg):
        self.notes.append(msg)

    def print(self):
        for n in self.notes:
            print("  ok   " + n)
        for e in self.errors:
            print("  FAIL " + e)
        print(f"{self.name}: {'PASS' if not self.errors else 'FAIL'} ({len(self.errors)} error(s))")


# ---------------------------------------------------------------- 1. schema (the subset of JSON Schema we use)
def validate(inst, schema, root, path, rep):
    if "$ref" in schema:
        ref = schema["$ref"]
        node = root
        for part in ref.lstrip("#/").split("/"):
            node = node[part]
        return validate(inst, node, root, path, rep)
    types = schema.get("type")
    if types:
        tl = types if isinstance(types, list) else [types]
        okt = {"object": isinstance(inst, dict), "array": isinstance(inst, list), "string": isinstance(inst, str),
               "integer": isinstance(inst, int) and not isinstance(inst, bool),
               "number": isinstance(inst, (int, float)) and not isinstance(inst, bool),
               "boolean": isinstance(inst, bool), "null": inst is None}
        if not any(okt[t] for t in tl):
            rep.err(path or "/", f"expected {types}, got {type(inst).__name__}")
            return
    if "const" in schema and inst != schema["const"]:
        rep.err(path, f"must be {schema['const']!r}")
    if "enum" in schema and inst not in schema["enum"]:
        rep.err(path, f"{inst!r} not one of {schema['enum']}")
    if isinstance(inst, str) and "pattern" in schema and not re.search(schema["pattern"], inst):
        rep.err(path, f"{inst!r} does not match {schema['pattern']}")
    if isinstance(inst, str) and "maxLength" in schema and len(inst) > schema["maxLength"]:
        rep.err(path, f"{len(inst)} characters; at most {schema['maxLength']} (it must fit a phone)")
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in schema and inst < schema["minimum"]:
            rep.err(path, f"below {schema['minimum']}")
        if "maximum" in schema and inst > schema["maximum"]:
            rep.err(path, f"above {schema['maximum']}")
        if "exclusiveMinimum" in schema and inst <= schema["exclusiveMinimum"]:
            rep.err(path, f"must be > {schema['exclusiveMinimum']}")
    if isinstance(inst, list):
        if len(inst) < schema.get("minItems", 0):
            rep.err(path, f"needs at least {schema['minItems']} item(s)")
        if "maxItems" in schema and len(inst) > schema["maxItems"]:
            rep.err(path, f"at most {schema['maxItems']} item(s)")
        if "items" in schema:
            for i, v in enumerate(inst):
                validate(v, schema["items"], root, f"{path}[{i}]", rep)
    if isinstance(inst, dict):
        for k in schema.get("required", []):
            if k not in inst:
                rep.err(path or "/", f"missing '{k}'")
        props = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        for k, v in inst.items():
            if k in props:
                validate(v, props[k], root, f"{path}.{k}", rep)
            elif extra is False:
                rep.err(path or "/", f"unknown field '{k}'")
            elif isinstance(extra, dict):
                validate(v, extra, root, f"{path}.{k}", rep)
    if "oneOf" in schema:
        ok = 0
        for sub in schema["oneOf"]:
            probe = Report("probe")
            validate(inst, sub, root, path, probe)
            ok += not probe.errors
        if ok != 1:
            rep.err(path or "/", f"must match exactly one of {len(schema['oneOf'])} forms (matches {ok})")
    for sub in schema.get("allOf", []):
        if "if" in sub:
            probe = Report("probe")
            validate(inst, sub["if"], root, path, probe)
            if not probe.errors and "then" in sub:
                validate(inst, sub["then"], root, path, rep)
        else:
            validate(inst, sub, root, path, rep)


# ---------------------------------------------------------------- 2-3. math
class Math:
    """'parse' substitutes the quantities, so sympy can prove a chain. Rendering is done by Printer, from the
    written syntax, so the proof and the formula on screen come from the same string."""

    def __init__(self, spec, rep):
        m = spec["math"]
        self.rep = rep
        self.sym = {k: sp.Symbol(k, positive=True) for k in m["symbols"]}
        self.sample = {self.sym[k]: v.get("sample", 1) for k, v in m["symbols"].items()}
        self.ns = dict(self.sym)
        self.ns.update({"pi": sp.pi, "sqrt": sp.sqrt, "Rational": sp.Rational, "v": lambda x: x})
        self.q = {}
        self.meta = m["quantities"]
        for name, d in m["quantities"].items():
            e = self.parse(d["expr"], f"math.quantities.{name}")
            if e is not None:
                self.q[name] = e
                self.ns[name] = e

    def parse(self, s, where):
        try:
            return sp.sympify(s, locals=self.ns)
        except Exception as e:  # noqa: BLE001
            self.rep.err(where, f"cannot parse {s!r}: {e}")
            return None

    def value(self, name):
        return sp.simplify(self.q[name])

    def value_factors(self, name):
        """The value as a list of simple factors (4, pi, r**2) when it is a plain product, else None.
        Lets a move strike out part of a value (the pi r^2 in 4 pi r^2)."""
        v = self.value(name)
        if not v.is_Mul:
            return None
        fs = v.as_ordered_factors()
        simple = lambda f: ((f.is_Integer and f > 0) or f.is_Symbol or f == sp.pi
                            or (f.is_Pow and f.base.is_Symbol and f.exp.is_Integer and f.exp > 0))
        return fs if all(simple(f) for f in fs) else None

    def value_tex(self, name):
        fs = self.value_factors(name)
        return " ".join(sp.latex(f) for f in fs) if fs else sp.latex(self.value(name))

    def equal(self, a, b):
        d = sp.simplify(a - b)
        if d == 0:
            return True
        free = list(d.free_symbols)    # belt and braces: numeric spot checks at random positive values
        for _ in range(5):
            vals = {s: random.uniform(0.3, 3.0) for s in free}
            if abs(complex(d.evalf(subs=vals))) > 1e-9 * (1 + abs(complex(a.evalf(subs=vals)))):
                return False
        return True


class Printer:
    """Prints a chain expression exactly as written (from its Python syntax tree, not from sympy, which would
    reorder and flatten it): a/b as \\frac, (a/b)/(c/d) as a nested fraction, factors in the written order.
    Every quantity is wrapped in \\htmlData{q=name}{...} so the player can link it to the figure; v(name)
    prints the quantity's value, linked to it."""
    FUNCS = {"sqrt": lambda a: r"\sqrt{%s}" % a[0], "Rational": lambda a: r"\frac{%s}{%s}" % (a[0], a[1])}

    def __init__(self, M):
        self.M = M
        self.marks = {}

    def doprint(self, s):
        return self.render(ast.parse(s, mode="eval").body)

    def render(self, tree, marks=None):
        """marks: {id(node): None} strikes out that node, {id(v-node): {i, ...}} strikes out factors i of its value."""
        self.marks = marks or {}
        try:
            return self.p(tree)
        finally:
            self.marks = {}

    def value_parens(self, name, ctx):
        """Does v(name) need brackets here? ctx 'pow' (a base) or 'factor' (after another factor)."""
        val = self.M.value(name)
        if ctx == "pow":
            return not (val.is_Symbol or (val.is_Integer and val > 0))
        return val.is_Add or val.could_extract_minus_sign() or (val.is_Mul and val.as_coeff_Mul()[0] != 1)

    def p(self, n, ctx=None):
        out = self._p(n, ctx)
        return r"\cancel{%s}" % out if id(n) in self.marks and self.marks[id(n)] is None else out

    def _p(self, n, ctx=None):
        M = self.M
        if isinstance(n, ast.Name):
            if n.id in M.q:
                return r"\htmlData{q=%s}{%s}" % (n.id, M.meta[n.id]["sym"])
            if n.id == "pi":
                return r"\pi"
            if n.id in M.sym:
                return sp.latex(M.sym[n.id])
            raise ValueError(f"unknown name {n.id!r}")
        if isinstance(n, ast.Constant):
            return str(n.value)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            if n.func.id == "v" and len(n.args) == 1 and isinstance(n.args[0], ast.Name) and n.args[0].id in M.q:
                name = n.args[0].id
                body = M.value_tex(name)
                subs = self.marks.get(id(n))
                if isinstance(subs, set):
                    body = " ".join(r"\cancel{%s}" % sp.latex(f) if i in subs else sp.latex(f)
                                    for i, f in enumerate(M.value_factors(name)))
                if ctx and self.value_parens(name, ctx):
                    body = r"\left(%s\right)" % body
                return r"\htmlData{q=%s}{%s}" % (name, body)
            if n.func.id in self.FUNCS:
                return self.FUNCS[n.func.id]([self.p(a) for a in n.args])
            raise ValueError(f"unknown function {n.func.id!r}")
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            inner = self.p(n.operand, "factor")
            return "-" + (r"\left(%s\right)" % inner if self.is_sum(n.operand) else inner)
        if isinstance(n, ast.BinOp):
            if isinstance(n.op, ast.Div):
                return r"\frac{%s}{%s}" % (self.p(n.left), self.p(n.right))
            if isinstance(n.op, ast.Pow):
                base = self.p(n.left, "pow")
                if isinstance(n.left, (ast.BinOp, ast.UnaryOp)):
                    base = r"\left(%s\right)" % base
                return "%s^{%s}" % (base, self.p(n.right))
            if isinstance(n.op, ast.Mult):
                left = self.p(n.left, "factor" if not isinstance(n.left, ast.BinOp) else None)
                right = self.p(n.right, "factor")
                if self.is_sum(n.left):
                    left = r"\left(%s\right)" % left
                if self.is_sum(n.right):
                    right = r"\left(%s\right)" % right
                frac = isinstance(n.left, ast.BinOp) and isinstance(n.left.op, ast.Div) and isinstance(n.right, ast.BinOp) and isinstance(n.right.op, ast.Div)
                sep = r" \times " if frac else r" \cdot " if (re.search(r"\d$", left) and re.match(r"\d", right)) else " "
                return left + sep + right
            if isinstance(n.op, (ast.Add, ast.Sub)):
                right = self.p(n.right)
                if isinstance(n.op, ast.Sub) and self.is_sum(n.right):
                    right = r"\left(%s\right)" % right
                return "%s %s %s" % (self.p(n.left), "+" if isinstance(n.op, ast.Add) else "-", right)
        raise ValueError(f"cannot print {ast.dump(n)}")

    @staticmethod
    def is_sum(n):
        return isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub))


def ratio_of(tex):
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)\s*", tex)
    return sp.nsimplify(m.group(1)) / sp.nsimplify(m.group(2)) if m else None


def check_math(spec, M, rep):
    ans = M.parse(spec["math"]["answer"]["expr"], "math.answer.expr")
    if ans is None:
        return None
    ans = sp.simplify(ans)
    if ans.free_symbols:
        rep.err("math.answer", f"answer still depends on {sorted(map(str, ans.free_symbols))}: {ans}")
        return None
    opts = spec["question"]["options"]
    key = spec["question"]["answer"]
    if key > len(opts):
        rep.err("question.answer", f"option {key} does not exist")
        return ans
    hits = []
    for i, o in enumerate(opts, 1):
        v = M.parse(o["value"], f"question.options[{i}].value")
        if v is None:
            continue
        r = ratio_of(o["tex"])
        if r is not None and not M.equal(r, v):
            rep.err(f"question.options[{i}]", f"tex {o['tex']!r} is {r} but value says {v}")
        if M.equal(v, ans):
            hits.append(i)
        if i != key and not o.get("why_wrong"):
            rep.err(f"question.options[{i}]", "wrong option without why_wrong")
    if hits != [key]:
        rep.err("question.answer", f"answer {ans} matches option(s) {hits}, key says {key}")
    else:
        rep.note(f"answer = {ans}, option {key}, and only option {key}")
    return ans


# ---------------------------------------------------------------- 3-4. lines: prove, render, link
MACRO = re.compile(r"\\([qv])\{([A-Za-z_][A-Za-z0-9_]*)\}")


def expand(tex, M, rep, where):
    """\\q{name} -> linked symbol, \\v{name} -> linked value."""
    def sub(m):
        kind, name = m.groups()
        if name not in M.q:
            rep.err(where, f"\\{kind}{{{name}}}: no quantity {name!r}")
            return name
        body = M.meta[name]["sym"] if kind == "q" else M.value_tex(name)
        return r"\htmlData{q=%s}{%s}" % (name, body)
    return MACRO.sub(sub, tex)


def split_top(s):
    """Split TeX at top-level '=' (outside braces and \\left..\\right), keeping '=' with the right-hand piece."""
    out, depth, cur, i = [], 0, "", 0
    while i < len(s):
        c = s[i]
        if c == "\\":
            m = re.match(r"\\(left|right)\b", s[i:])
            if m:
                depth += 1 if m.group(1) == "left" else -1
            w = re.match(r"\\([A-Za-z]+|.)", s[i:]).group(0)
            cur += w
            i += len(w)
            continue
        if c == "{":
            depth += 1
        if c == "}":
            depth -= 1
        if c == "=" and depth == 0 and cur.strip():
            out.append(cur)
            cur = ""
        cur += c
        i += 1
    if cur.strip():
        out.append(cur)
    return out


def links(tex):
    return list(dict.fromkeys(re.findall(r"\\htmlData\{q=([A-Za-z0-9_]+)\}", tex)))


def render_line(line, M, P, rep, where):
    """Prove one line and render it into pieces [{tex, q}] (q = the quantities the piece names)."""
    chunks, n = [], 0
    if "maths" in line:
        # a moving calculation: the page's own engines check it (every frame must draw); it has no pieces to link
        import blocks
        n0 = len(rep.errors)
        validate(line["maths"], MATHS_FORMAT, MATHS_FORMAT, where + ".maths", rep)
        if len(rep.errors) == n0:
            blocks.check_node([{"where": where + ".maths", "kind": "maths", "spec": line["maths"]}], rep)
        out = {"maths": line["maths"], "chunks": []}
        if line.get("why"):
            out["why"] = line["why"]
        return out, 0
    if "eq" in line:
        proof = [M.parse(s, where) for s in line["eq"]]
        if None not in proof:
            for a, c, sa, sc in zip(proof, proof[1:], line["eq"], line["eq"][1:]):
                if not M.equal(a, c):
                    rep.err(where, f"not equal: {sa}  vs  {sc}  ({sp.simplify(a)} vs {sp.simplify(c)})")
            n += len(proof) - 1
        for k, s in enumerate(line["eq"]):
            try:
                t = P.doprint(s)
            except (ValueError, SyntaxError) as e:
                rep.err(where, f"cannot render {s!r}: {e}")
                continue
            chunk = {"tex": ("=" if k else "") + t, "q": links(t)}
            if k and None not in proof:
                mv = moves.detect(line["eq"][k - 1], s, M, P)
                if mv:
                    if mv["kind"] == "cancel":
                        mv["prev_tex"] = ("=" if k > 1 else "") + mv["prev_tex"]
                    chunk["move"] = mv
            chunks.append(chunk)
    else:
        for h in line["holds"]:
            lhs, _, rhs = h.partition("==")
            a, c = M.parse(lhs, where), M.parse(rhs, where)
            if a is not None and c is not None:
                if not M.equal(a, c):
                    rep.err(where, f"does not hold: {h}")
                n += 1
        tex = expand(line["tex"], M, rep, where)
        chunks = [{"tex": t, "q": links(t)} for t in split_top(tex)]
    out = {"chunks": chunks}
    if line.get("why"):
        out["why"] = line["why"]
    return out, n


def build_steps(spec, M, rep):
    P = Printer(M)
    out, total = [], 0
    for i, st in enumerate(spec["steps"]):
        lines = []
        for li, line in enumerate(st["lines"]):
            r, n = render_line(line, M, P, rep, f"steps[{i}].lines[{li}]")
            lines.append(r)
            total += n
        out.append({"lines": lines})
    return out, total


def quantity_table(spec, M, rep):
    """What the page needs to link a quantity: symbol, value, role, words. Answer/unknown values are not shipped."""
    out = {}
    for name, d in spec["math"]["quantities"].items():
        if name not in M.q:
            continue
        e = {"sym": d["sym"], "role": d["role"], "label": d["label"]}
        if d["role"] in ("given", "derived"):
            e["value"] = M.value_tex(name)
        out[name] = e
    return out


def given_line(spec, M):
    """Given quantities with the same value share one entry: 'F_1 = F_2 = F'."""
    groups = {}
    for name, d in spec["math"]["quantities"].items():
        if d["role"] == "given" and name in M.q:
            groups.setdefault(M.value_tex(name), []).append(name)
    out = []
    for val, names in groups.items():
        syms = " = ".join(r"\htmlData{q=%s}{%s}" % (n, spec["math"]["quantities"][n]["sym"]) for n in names)
        same = len(names) == 1 and val == spec["math"]["quantities"][names[0]]["sym"]
        out.append({"tex": syms if same else f"{syms} = {val}", "q": names})
    return out


# ---------------------------------------------------------------- 5. answer leak
def norm(s):
    return re.sub(r"\s+", "", s.lower())


def reveal_index(spec, rep):
    marks = [i for i, s in enumerate(spec["steps"]) if s.get("reveals_answer")]
    if len(marks) != 1:
        rep.err("steps", f"exactly one step must set reveals_answer (found {len(marks)})")
        return None
    ri = marks[0]
    for i, s in enumerate(spec["steps"]):
        if s.get("kind") == "check" and i <= ri:
            rep.err(f"steps[{i}]", "a check step must come after the step that reveals the answer")
    return ri


def check_leak(spec, M, rep, ri, ans):
    if ri is None:
        return
    key = spec["question"]["answer"]
    phrases = list(spec["math"]["answer"].get("phrases", []))
    phrases.append(spec["question"]["options"][key - 1]["tex"])
    phrases = list(dict.fromkeys(phrases))
    early = [("plan", spec.get("plan", ""))]
    th = spec.get("think") or {}
    early += [("think", th.get("ask", "")), ("think", th.get("reveal", ""))] + [("think", o) for o in th.get("options", [])]
    for i, st in enumerate(spec["steps"][:ri]):
        early.append((f"steps[{i}]", st["title"]))
        for li, line in enumerate(st["lines"]):
            early += [(f"steps[{i}].lines[{li}]", line.get("why", "")), (f"steps[{i}].lines[{li}]", line.get("tex", ""))]
            # a line whose value IS the answer gives it away, however it is written
            for s in list(line.get("eq", [])) + [x for h in line.get("holds", []) for x in h.split("==")]:
                e = M.parse(s, f"steps[{i}].lines[{li}]")
                if e is not None and ans is not None and not sp.simplify(e).free_symbols and M.equal(e, ans):
                    rep.err(f"steps[{i}].lines[{li}]", f"{s!r} equals the answer, before step {ri + 1}")
    for where, t in early:
        for p in phrases:
            if p and t and norm(p) in norm(t):
                rep.err(where, f"mentions the answer ({p!r}) before step {ri + 1}")
    rep.note(f"nothing names or equals the answer before step {ri + 1} ({spec['steps'][ri]['title']!r})")


# ---------------------------------------------------------------- 6. think first
def check_think(spec, M, rep):
    th = spec.get("think")
    if not th:
        return None
    a, c = th["compare"]
    if a not in M.q or c not in M.q:
        rep.err("think.compare", f"unknown quantity in {th['compare']}")
        return None
    d = sp.simplify(M.q[a] - M.q[c])
    signs = set()
    for _ in range(6):
        vals = {s: random.uniform(0.3, 3.0) for s in d.free_symbols}
        x = float(d.evalf(subs=vals))
        signs.add(0 if abs(x) < 1e-12 else (1 if x > 0 else -1))
    if len(signs) != 1:
        rep.err("think", f"{a} vs {c}: which is larger depends on the values; not a fair question")
        return None
    right = {1: 0, -1: 1, 0: 2}[signs.pop()]
    rep.note(f"think first: right option is {th['options'][right]!r} (worked out from {a} - {c})")
    return right


# ---------------------------------------------------------------- 7. figure
def label_of(spec, M, qname, rep, where, show_value):
    qs = spec["math"]["quantities"]
    if qname not in qs:
        rep.err(where, f"unknown quantity {qname!r}")
        return None
    d = qs[qname]
    tex = d["sym"]
    if d.get("relative_to"):
        base = d["relative_to"]
        if base not in M.q:
            rep.err(where, f"relative_to {base!r} is not a quantity")
            return None
        f = sp.simplify(M.q[qname] / M.q[base])
        if f.free_symbols:
            rep.err(where, f"{qname}/{base} = {f} is not a number")
            return None
        btex = qs[base]["sym"]
        tex = btex if f == 1 else (sp.latex(f) + btex if f.is_integer
                                   else r"\tfrac{%s}{%s}" % (sp.fraction(f)[0], sp.fraction(f)[1]) + btex)
    elif show_value and d["role"] in ("given", "derived"):
        val = M.value_tex(qname)
        if val != d["sym"]:
            tex = f"{d['sym']} = {val}"
    return {"tex": tex, "role": d["role"], "q": qname}


def sample_value(M, qname, rep, where):
    e = M.q.get(qname)
    if e is None:
        rep.err(where, f"unknown quantity {qname!r}")
        return None
    v = float(e.subs(M.sample))
    if not math.isfinite(v) or v <= 0:
        rep.err(where, f"{qname} has no positive sample value ({v})")
        return None
    return v


def compute_compare_wires(spec, M, rep):
    fig = spec["figure"]
    wires = fig["wires"]
    vals = {}
    for w in wires:
        for k in ("radius", "length", "force"):
            vals[(w["id"], k)] = sample_value(M, w[k], rep, f"figure.wires[{w['id']}].{k}")
    if None in vals.values():
        return None
    out = []
    rmax = max(vals[(w["id"], "radius")] for w in wires)
    lmax = max(vals[(w["id"], "length")] for w in wires)
    fmax = max(vals[(w["id"], "force")] for w in wires)
    for w in wires:
        rr = vals[(w["id"], "radius")] / rmax
        lr = vals[(w["id"], "length")] / lmax
        fr = vals[(w["id"], "force")] / fmax
        width, xr = round(WIRE_MAX_W * rr, 2), round(XSEC_MAX_R * rr, 2)
        if width < WIRE_MIN_W or xr < XSEC_MIN_R:
            rep.err(f"figure.wires[{w['id']}]", f"radius ratio too large to draw to scale ({rr:.3f}); needs a 'not to scale' figure")
        labels = {}
        for layer, qn in w.get("labels", {}).items():
            if layer not in LABEL_LAYERS:
                rep.err(f"figure.wires[{w['id']}].labels", f"unknown layer {layer!r}")
                continue
            lab = label_of(spec, M, qn, rep, f"figure.wires[{w['id']}].labels.{layer}", layer in ("r", "A", "L"))
            if lab:
                labels[layer] = lab
        if w["labels"].get("r") not in (None, w["radius"]) or w["labels"].get("F") not in (None, w["force"]):
            rep.err(f"figure.wires[{w['id']}].labels", "the r / F label must be the wire's own radius / force quantity")
        out.append({"id": w["id"], "name": w["name"], "material": w.get("material", "steel"),
                    "width": width, "length": round(WIRE_MAX_LEN * lr, 2), "xsec_r": xr,
                    "dots": max(1, round(DOTS_MAX * fr)), "radius_q": w["radius"], "labels": labels})
    a, b = out
    ra = vals[(wires[0]["id"], "radius")] / vals[(wires[1]["id"], "radius")]
    if abs(a["width"] / b["width"] - ra) > 0.02 * ra or abs(a["xsec_r"] / b["xsec_r"] - ra) > 0.02 * ra:
        rep.err("figure", "drawn radii are not in the ratio of the quantities")
    else:
        rep.note(f"figure drawn to scale: radius ratio {ra:g} (widths {a['width']} : {b['width']})")
    return {"wires": out}


def layer_quantities(computed):
    """compare_wires: layer -> quantities it shows. 'stress' holds the answer labels."""
    lay = {"base": set(), "L": set(), "r": set(), "F": set(), "A": set(), "dots": set(), "stress": set()}
    for w in computed["wires"]:
        for layer, lab in w["labels"].items():
            lay[layer].add(lab["q"])
            if layer == "stress":
                lay["dots"].add(lab["q"])
    return lay


def figure_steps(spec, steps, computed, ri, rep):
    """What the figure shows at Given and at each step: a part appears once its quantity is given or used in a step
    so far; answer labels appear from the revealing step on. Nothing to author, nothing to get out of order."""
    fig = spec.get("figure")
    if not fig or fig["type"] != "compare_wires" or not computed:
        return None
    lay = layer_quantities(computed)
    roles = {k: d["role"] for k, d in spec["math"]["quantities"].items()}
    used = {q for q, r in roles.items() if r == "given"}

    def layers(revealed):
        out = ["base"]
        for name in ("L", "r", "A", "F", "dots"):
            if lay[name] & used:
                out.append(name)
        if revealed and lay["stress"] & used:
            out.append("stress")
        return out
    given = layers(False)
    per_step = []
    for i, st in enumerate(steps):
        used |= {q for ln in st["lines"] for ch in ln["chunks"] for q in ch["q"]}
        per_step.append(layers(ri is not None and i >= ri))
    used |= set(lay["stress"])
    final = layers(True)
    rep.note(f"figure: given {given}; " + "; ".join(f"step {i + 1} +{sorted(set(l) - set(([given] + per_step)[i]))}"
                                                     for i, l in enumerate(per_step)))
    links = {q for st in steps for ln in st["lines"] for ch in ln["chunks"] for q in ch["q"]}
    shown = set().union(*lay.values()) | {w["radius_q"] for w in computed["wires"]}
    dark = sorted(links - shown)
    rep.note(f"{len(links)} quantities linked in the steps; the figure shows {len(links & shown)}"
             + (f" (no figure part: {dark})" if dark else ""))
    # the page holds these back on the revealing step until its last piece is shown
    return {"given": given, "steps": per_step, "final": final, "answer": ["stress"]}


# stress-strain (or any 'labelled point' graph): the physics rules a drawn curve must satisfy
GRAPH_ORDER = ["origin", "proportional_limit", "elastic_limit", "yield", "ultimate", "fracture"]
GRAPH_LABELS = {
    "origin": {"O"},
    "proportional_limit": {"proportional limit"},
    "elastic_limit": {"elastic limit", "elastic limit (yield point)"},
    "yield": {"yield point", "elastic limit (yield point)"},
    "ultimate": {"ultimate tensile strength", "ultimate strength"},
    "fracture": {"fracture point", "fracture"},
}


def check_graph(fig, rep):
    pts = fig.get("points", [])
    if not pts:
        rep.err("figure.points", "no points")
        return
    ids = [p["id"] for p in pts]
    if len(set(ids)) != len(ids):
        rep.err("figure.points", "duplicate point ids")
    kinds = {}
    for i, p in enumerate(pts):
        ks = p["kind"] if isinstance(p["kind"], list) else [p["kind"]]
        for k in ks:
            if k not in GRAPH_ORDER:
                rep.err(f"point {p['id']}", f"unknown kind {k!r}")
            elif k in kinds:
                rep.err(f"point {p['id']}", f"second {k} point")
            else:
                kinds[k] = i
        lab = p.get("label", "")
        if "break" in lab.lower():
            rep.err(f"point {p['id']}", f"label {lab!r}: 'breaking' is ambiguous (ultimate or fracture?); use the standard name")
        elif lab and not any(lab.lower() == l.lower() for k in ks for l in GRAPH_LABELS.get(k, ())):
            rep.err(f"point {p['id']}", f"label {lab!r} is not the name of a {'/'.join(ks)} point")
    missing = [k for k in GRAPH_ORDER if k not in kinds]
    for k in missing:
        rep.err("figure.points", f"missing the {k.replace('_', ' ')} point")
    if missing:
        return
    n_err = len(rep.errors)
    idx = [kinds[k] for k in GRAPH_ORDER]
    if idx != sorted(idx):
        rep.err("figure.points", "points out of order (must be O, proportional limit, elastic limit, yield, ultimate, fracture)")
    xs, ys = [p["x"] for p in pts], [p["y"] for p in pts]
    if any(b <= a for a, b in zip(xs, xs[1:])):
        rep.err("figure.points", "strain must increase strictly from point to point")
    o = pts[kinds["origin"]]
    if (o["x"], o["y"]) != (0, 0) or kinds["origin"] != 0:
        rep.err("point " + o["id"], "the curve starts at the origin (0, 0)")
    if kinds["fracture"] != len(pts) - 1:
        rep.err("figure.points", "the curve must end at the fracture point; nothing is drawn beyond fracture")
    u = kinds["ultimate"]
    if any(y >= ys[u] for i, y in enumerate(ys) if i != u):
        rep.err("point " + pts[u]["id"], "ultimate tensile strength must be the single highest stress on the curve")
    if any(b < a for a, b in zip(ys[:u], ys[1:u + 1])):
        rep.err("figure.points", "stress may not fall before the ultimate point")
    if ys[-1] >= ys[u]:
        rep.err("point " + pts[-1]["id"], "fracture stress must be below the ultimate stress (necking)")
    p, e = kinds["proportional_limit"], kinds["elastic_limit"]
    if p != 1:
        rep.err("figure.points", "the proportional limit is the first point after O (the straight part O to P)")
    s0 = ys[p] / xs[p]
    if e > p and (ys[e] - ys[p]) / (xs[e] - xs[p]) > s0 + 1e-9:
        rep.err("figure.points", "the curve may not get steeper after the proportional limit")
    regions = {r["kind"]: r for r in fig.get("regions", [])}
    el = regions.get("elastic")
    pid = {k: pts[i]["id"] for k, i in kinds.items()}
    if not el or el["from"] != pid["origin"] or el["to"] != pid["elastic_limit"]:
        rep.err("figure.regions", f"the elastic region runs from {pid['origin']} to the elastic limit {pid['elastic_limit']}")
    pl = regions.get("plastic")
    if not pl or pl["from"] != pid["elastic_limit"] or pl["to"] != pid["fracture"]:
        rep.err("figure.regions", f"the plastic region runs from the elastic limit {pid['elastic_limit']} to fracture {pid['fracture']}")
    for r in fig.get("regions", []):
        if r["kind"] not in ("elastic", "plastic", "necking"):
            rep.err("figure.regions", f"unknown region {r['kind']!r}")
        if r["kind"] == "necking" and (r["from"] != pid["ultimate"] or r["to"] != pid["fracture"]):
            rep.err("figure.regions", "necking runs from the ultimate point to fracture")
    if len(rep.errors) == n_err and not n_err:
        rep.note(f"graph points in order {ids}; elastic {el['from']}-{el['to']}, plastic {pl['from']}-{pl['to']}; ends at fracture")


# ---------------------------------------------------------------- 7. tex
def tex_lint(spec, rep, steps, extra):
    def lint(s, where):
        depth = 0
        for ch in re.sub(r"\\[{}]", "", s):
            depth += ch == "{"
            depth -= ch == "}"
            if depth < 0:
                break
        if depth != 0:
            rep.err(where, f"unbalanced braces in {s!r}")
        if "$" in s:
            rep.err(where, "display tex must not contain $")
    for i, st in enumerate(steps):
        for ln in st["lines"]:
            for ch in ln["chunks"]:
                lint(ch["tex"], f"steps[{i}]")
    for where, t in extra:
        lint(t, where)
    for name, d in spec["math"]["quantities"].items():
        lint(d["sym"], f"math.quantities.{name}.sym")
    for i, o in enumerate(spec["question"]["options"], 1):
        lint(o["tex"], f"question.options[{i}].tex")
    texts = [("question.stem", l) for l in spec["question"]["stem"]] + [(k, spec.get(k, "")) for k in ("plan", "mistake", "remember")]
    texts += [(f"steps[{i}]", t) for i, st in enumerate(spec["steps"]) for t in [st["title"]] + [l.get("why", "") for l in st["lines"]]]
    for where, t in texts:
        if t.count("$") % 2:
            rep.err(where, f"unpaired $ in {t!r}")


# ---------------------------------------------------------------- driver
def spec_hash(spec):
    """md5 of the authored spec (without 'computed'): tools/publish_solution.py refuses a build that is older than its source."""
    body = {k: v for k, v in spec.items() if k != "computed"}
    return hashlib.md5(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def run_checks(spec, name):
    if spec.get("schema_version") == "3.2":   # theory solutions built from explanation tools; numericals never get here
        import blocks
        return blocks.run_checks(spec, name)
    rep = Report(name)
    with open(SCHEMA) as fh:
        schema = json.load(fh)
    validate(spec, schema, schema, "", rep)
    if rep.errors:
        return rep, None
    rep.note("schema qx-solution 3.0")
    M = Math(spec, rep)
    ans = check_math(spec, M, rep)
    e0 = len(rep.errors)
    steps, n = build_steps(spec, M, rep)
    if len(rep.errors) == e0:
        rep.note(f"{n} equalities in {len(steps)} steps proved with sympy; every formula is rendered from its proof or carries 'holds'")
        mv = [f"step {i + 1}: {c['move']['kind']} {','.join(c['move']['q'])}" for i, st in enumerate(steps)
              for ln in st["lines"] for c in ln["chunks"] if c.get("move")]
        rep.note(f"moves found (animated on the page): {mv or 'none'}")
    ri = reveal_index(spec, rep)
    check_leak(spec, M, rep, ri, ans)
    ask = expand(spec["math"]["answer"]["tex"], M, rep, "math.answer.tex")
    key = spec["question"]["options"][spec["question"]["answer"] - 1]["tex"] if spec["question"]["answer"] <= len(spec["question"]["options"]) else "?"
    computed = {"built_by": BUILD_VERSION, "source_hash": spec_hash(spec), "answer_value": str(ans) if ans is not None else None,
                "quantities": quantity_table(spec, M, rep), "given": given_line(spec, M),
                "find": ask + r"=\ ?", "answer_line": f"{ask}={key}",
                "reveal_step": ri, "think_right": check_think(spec, M, rep), "steps": steps}
    fig = spec.get("figure")
    if fig:
        if fig["type"] == "compare_wires":
            computed["figure"] = compute_compare_wires(spec, M, rep)
            computed["layers"] = figure_steps(spec, steps, computed["figure"], ri, rep)
        elif fig["type"] == "stress_strain":
            check_graph(fig, rep)
            computed["figure"] = {}
    tex_lint(spec, rep, steps, [("find", computed["find"]), ("answer_line", computed["answer_line"])]
             + [("given", g["tex"]) for g in computed["given"]])
    return rep, computed


def build(qid):
    src = os.path.join(QDIR, qid + ".json")
    with open(src) as fh:
        spec = json.load(fh)
    spec.pop("computed", None)
    rep, computed = run_checks(spec, qid)
    if not rep.errors:
        spec["computed"] = computed
        os.makedirs(DIST, exist_ok=True)
        with open(os.path.join(DIST, qid + ".json"), "w") as fh:
            json.dump(spec, fh, indent=1, ensure_ascii=False)
        rep.note(f"wrote frontend/solution/data/{qid}.json")
        write_index()
    rep.print()
    return not rep.errors


def write_index():
    ids = sorted(f[:-5] for f in os.listdir(DIST) if re.fullmatch(r"[A-Z]{4}_Q\d{3}\.json", f))
    with open(os.path.join(DIST, "index.json"), "w") as fh:
        json.dump({"questions": ids}, fh, indent=1)


def check_dist(path):
    with open(path) as fh:
        spec = json.load(fh)
    stored = spec.pop("computed", None)
    rep, computed = run_checks(spec, os.path.basename(path))
    if not rep.errors and stored != json.loads(json.dumps(computed)):
        rep.err("computed", "stale: rebuild with 'solspec.py build' (the computed block does not match the spec)")
    rep.print()
    return not rep.errors


def check_graph_file(path):
    with open(path) as fh:
        fig = json.load(fh)
    rep = Report(os.path.basename(path))
    check_graph(fig, rep)
    rep.print()
    return not rep.errors


if __name__ == "__main__":
    random.seed(7)
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "build":
        ids = sorted(f[:-5] for f in os.listdir(QDIR) if re.fullmatch(r"[A-Z]{4}_Q\d{3}\.json", f)) if a[1] == "--all" else [a[1]]
        sys.exit(0 if all([build(i) for i in ids]) else 1)
    if len(a) == 2 and a[0] == "check":
        sys.exit(0 if check_dist(a[1]) else 1)
    if len(a) == 2 and a[0] == "graph":
        sys.exit(0 if check_graph_file(a[1]) else 1)
    sys.exit(__doc__)
