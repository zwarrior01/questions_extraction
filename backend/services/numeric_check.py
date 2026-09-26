"""
Free answer-key check for numerical items (the "checker" in a paper-setting board).

The setter writes ``design.calc``: a plain arithmetic expression that computes the key from the
stem's numbers (e.g. "sqrt(45*10*2)" or "(30 - 0.25*20)/5 * 2"). Here we evaluate it safely
(AST whitelist, no eval) and compare it with the numeric value of the keyed option. A mismatch,
or a distractor that also equals the result, is a defect caught before any moderator tokens
are spent. Anything we cannot parse is skipped -- this check never produces false alarms on
symbolic or conceptual items.
"""

import ast
import math
import operator
import re
from typing import Any, Dict, List, Optional

_BIN = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: operator.pow, ast.Mod: operator.mod}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def _deg(f):
    return lambda x: f(math.radians(x))


_FUNCS = {
    "sqrt": math.sqrt, "cbrt": lambda x: math.copysign(abs(x) ** (1 / 3), x), "exp": math.exp,
    "log": math.log, "ln": math.log, "log10": math.log10, "log2": math.log2, "abs": abs,
    "sin": math.sin, "cos": math.cos, "tan": math.tan, "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "sind": _deg(math.sin), "cosd": _deg(math.cos), "tand": _deg(math.tan),
    "degrees": math.degrees, "radians": math.radians, "min": min, "max": max, "round": round,
}
_CONSTS = {"pi": math.pi, "e": math.e}


def safe_eval(expr: str) -> Optional[float]:
    """Evaluates a numeric expression; returns None for anything outside plain arithmetic."""
    if not expr or len(expr) > 300:
        return None
    src = str(expr).replace("^", "**").replace("×", "*").replace("÷", "/").strip()
    try:
        tree = ast.parse(src, mode="eval")
    except SyntaxError:
        return None

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _BIN:
            left, right = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and abs(right) > 100:
                raise ValueError("exponent too large")
            return _BIN[type(n.op)](left, right)
        if isinstance(n, ast.UnaryOp) and type(n.op) in _UNARY:
            return _UNARY[type(n.op)](ev(n.operand))
        if isinstance(n, ast.Name) and n.id in _CONSTS:
            return _CONSTS[n.id]
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _FUNCS and not n.keywords:
            return _FUNCS[n.func.id](*[ev(a) for a in n.args])
        raise ValueError(f"unsupported: {type(n).__name__}")

    try:
        val = float(ev(tree))
    except Exception:
        return None
    return val if math.isfinite(val) else None


# ---------------------------------------------------------------------------
# Reading a number out of an option / key written in LaTeX
# ---------------------------------------------------------------------------

_UNITS = {
    "m", "cm", "mm", "km", "nm", "um", "s", "ms", "min", "h", "hr", "kg", "g", "mg", "n", "kn", "j", "kj", "ev", "mev",
    "w", "kw", "pa", "kpa", "atm", "k", "hz", "khz", "mhz", "v", "a", "ma", "c", "rad", "mol", "l", "ml", "t", "wb",
    "ohm", "f", "uf", "db", "cal", "kcal", "deg", "percent", "unit", "units", "rpm", "kmph", "kmh", "per",
}


def _latex_to_expr(s: str) -> Optional[str]:
    """LaTeX numeric expression -> arithmetic string; None when it contains non-unit symbols."""
    s = s.replace("$", " ").strip()
    s = s.replace("\\left", "").replace("\\right", "").replace("\\cdot", "*").replace("\\times", "*")
    s = re.sub(r"\\[,;!:]|\\ |~", " ", s)
    s = re.sub(r"\^\s*\{?\s*\\circ\s*\}?|\\degree|°", " deg", s)
    s = s.replace("\\%", " percent").replace("%", " percent")
    # units written as \text{m s}^{-2}, \mathrm{kg}, \text{ cm}^{-1}: keep the words (checked below), drop exponents
    s = re.sub(r"\\(?:text|mathrm|rm)\s*\{([^{}]*)\}(?:\s*\^\s*(?:\{[^{}]*\}|-?\d+))?", lambda m: " " + m.group(1) + " ", s)
    for _ in range(4):  # nested fractions / roots
        s = re.sub(r"\\d?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"((\1)/(\2))", s)
        s = re.sub(r"\\sqrt\s*\[(\d+)\]\s*\{([^{}]*)\}", r"((\2)**(1/\1))", s)
        s = re.sub(r"\\sqrt\s*\{([^{}]*)\}", r"sqrt(\1)", s)
        s = re.sub(r"\\sqrt\s*(\d+(?:\.\d+)?)", r"sqrt(\1)", s)
    s = s.replace("\\pi", " pi ").replace("{", "(").replace("}", ")").replace("^", "**")
    if "\\" in s:
        return None  # any other LaTeX command (\mu, \theta, ...) means a symbolic option

    # split numeric core from trailing units
    words = re.findall(r"[A-Za-z]+", s)
    numeric_words = {"sqrt", "pi"}
    first_unit = None
    for w in re.finditer(r"[A-Za-z]+", s):
        if w.group(0) not in numeric_words:
            first_unit = w.start()
            break
    core = s if first_unit is None else s[:first_unit]
    rest = "" if first_unit is None else s[first_unit:]
    for w in re.findall(r"[A-Za-z]+", rest):
        if w.lower() not in _UNITS:
            return None  # "2 mg" is symbolic (m*g), "v0 + ..." is symbolic
    if any(w not in numeric_words for w in words if w in re.findall(r"[A-Za-z]+", core)):
        return None
    core = re.sub(r"(\d|\))\s*(sqrt|pi|\()", r"\1*\2", core)  # 2\sqrt{3} -> 2*sqrt(3)
    core = re.sub(r"\*\*\s*\(?\s*\)?$", "", core.strip())
    return core.strip().rstrip("*/+- ") or None


def number_from_text(text: Any) -> Optional[float]:
    """
    The numeric value of an option like "$20\\,\\text{m}$", "$\\frac{15}{\\sqrt{2}}\\,\\text{m s}^{-2}$",
    "$4.2 \\times 10^{3}$ J" or "60 kg". Returns None for symbolic or worded options.
    """
    s = str(text or "").strip()
    if not s or len(s) > 120:
        return None
    expr = _latex_to_expr(s)
    if not expr or not re.search(r"\d", expr):
        return None
    # "2 mg": the unit list contains mg, but a bare number followed by a symbol pair is ambiguous;
    # treat single-token 'mg' after a number without a space-separated unit context as symbolic.
    if re.fullmatch(r"\s*\$?\s*\d+(\.\d+)?\s*mg\s*\$?\s*", s):
        return None
    return safe_eval(expr)


def _close(a: float, b: float, rel: float) -> bool:
    return abs(a - b) <= max(rel * max(abs(a), abs(b)), 1e-9)


def check_item(item: Dict[str, Any], rel_tol: float = 0.02) -> List[str]:
    """Rigor issues from design.calc vs the key. Empty when the check passes or cannot apply."""
    design = item.get("design") if isinstance(item.get("design"), dict) else {}
    calc = str(design.get("calc") or "").strip()
    if not calc:
        return []
    value = safe_eval(calc)
    if value is None:
        return []
    q_type = str(item.get("question_type") or "").lower()
    inner = item.get("question_data") if isinstance(item.get("question_data"), dict) else {}

    if q_type == "fib":
        blanks = inner.get("blanks") or []
        key = number_from_text(blanks[0].get("correct")) if blanks and isinstance(blanks[0], dict) else None
        if key is not None and not _close(key, value, rel_tol):
            return [f"design.calc evaluates to {value:.4g} but the numerical answer is {key:.4g}; fix the key or the data"]
        return []

    if q_type != "mcq":
        return []
    options = [str(o.get("text", "") if isinstance(o, dict) else o) for o in inner.get("options") or []]
    key_text = str(inner.get("correct_answer") or "")
    if len(key_text) == 1 and key_text.upper() in "ABCD" and ord(key_text.upper()) - 65 < len(options):
        key_text = options[ord(key_text.upper()) - 65]
    key = number_from_text(key_text)
    if key is None:
        return []
    issues = []
    if not _close(key, value, rel_tol):
        issues.append(f"design.calc evaluates to {value:.4g} but the keyed option is {key:.4g}; fix the key or the data")
    for o in options:
        if o != key_text:
            v = number_from_text(o)
            if v is not None and _close(v, value, rel_tol / 2):
                issues.append(f"distractor '{o[:40]}' also equals the computed answer {value:.4g}")
                break
    return issues
