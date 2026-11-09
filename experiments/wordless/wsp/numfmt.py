"""Numbers for the wordless solver: read textbook values exactly, show them the way a textbook does.

Values are read as EXACT rationals (sympy) from their decimal text, so 0.05 / 0.15 folds to exactly 1/3 and
13230 x 1/9 to exactly 1470. Display: plain decimals for 0.001 <= |x| < 100000, a x 10^n otherwise.
"""
import math
import re
import sympy as sp


class ValueError_(ValueError):
    pass


_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
_NUM = re.compile(r"^\s*([+-]?)(\d+(?:\.\d*)?|\.\d+)\s*(?:(?:e|E)\s*([+-]?\d+)|(?:\*|x|×|\\times)\s*10\s*(?:\^|\*\*)\s*\{?\s*([+-−]?\d+)\s*\}?)?\s*$")


def parse_value(v):
    """'5.0', '1.03e3', '6.022 × 10^23', '22/7', 7, 1.5 -> (exact sympy number, sig figs, display tex)"""
    if isinstance(v, bool):
        raise ValueError_(f"'{v}' is not a number")
    if isinstance(v, int):
        v = str(v)
    if isinstance(v, float):
        v = repr(v)
    s = str(v).strip().replace("−", "-")
    s = re.sub(r"10([⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: "10^" + m.group(1).translate(_SUP), s)     # 10³, 1.03 × 10⁻³
    m = re.match(r"^\s*10\s*(?:\^|\*\*)\s*\{?\s*([+-]?\d+)\s*\}?\s*$", s)
    if m:                                   # a bare power of ten, as books print '10³ kg m⁻³'
        exp = int(m.group(1))
        return sp.Integer(10) ** exp, 1, r"10^{%d}" % exp
    m = re.match(r"^\s*([+-]?\d+)\s*/\s*(\d+)\s*$", s)
    if m:                                   # a fraction such as pi = 22/7
        r = sp.Rational(int(m.group(1)), int(m.group(2)))
        return r, 6, r"\tfrac{%s}{%s}" % (m.group(1).lstrip("+"), m.group(2))
    m = _NUM.match(s)
    if not m:
        raise ValueError_(f"cannot read the number '{v}'. Write numbers like '5.0', '1.03e3', '6.022e23' or '22/7'.")
    sign, mant, e1, e2 = m.groups()
    exp = int((e1 or e2 or "0").replace("−", "-"))
    r = sp.Rational(mant) * sp.Integer(10) ** exp
    if sign == "-":
        r = -r
    sig = sig_figs(mant)
    if e1 or e2:
        tex = f"{sign if sign == '-' else ''}{mant}" + (r"\times10^{%d}" % exp if exp != 0 else "")
    else:
        tex = f"{sign if sign == '-' else ''}{mant}"
    return r, sig, tex


def sig_figs(mant):
    """significant figures of a decimal mantissa string ('5.0' -> 2, '0.050' -> 2, '1350' -> 4)"""
    d = mant.replace(".", "").lstrip("0")
    return max(1, len(d)) if d else 1


def _round_sig(x, sig):
    if x == 0:
        return 0.0, 0
    e = math.floor(math.log10(abs(x)))
    return round(x, -e + sig - 1), e


def fmt(x, sig=4, keep_zeros=False):
    """number -> LaTeX. sig = significant figures. keep_zeros keeps trailing zeros (5.0 stays 5.0)."""
    x = float(x)
    if x == 0:
        return "0"
    neg = x < 0
    ax = abs(x)
    r, e = _round_sig(ax, sig)
    if r != 0:
        e = math.floor(math.log10(r))
    changed = not math.isclose(r, ax, rel_tol=1e-9)
    # plain decimal for 0.001..100000, unless rounding left padding zeros in front of the point (13230 -> 1.32 x 10^4)
    if 1e-3 <= r < 1e5 and not (changed and e + 1 > sig):
        dec = max(0, sig - 1 - e)
        s = f"{r:.{dec}f}"
        if not keep_zeros and "." in s:
            s = s.rstrip("0").rstrip(".")
        out = s
    else:
        m = r / 10 ** e
        s = f"{m:.{max(0, sig - 1)}f}"
        if not keep_zeros and "." in s:
            s = s.rstrip("0").rstrip(".")
        out = s + r"\times10^{%d}" % e
    return ("-" if neg else "") + out


def is_finite_decimal(r):
    """True if the rational has a terminating decimal expansion (denominator 2^a 5^b)"""
    q = int(sp.denom(r))
    for p in (2, 5):
        while q % p == 0:
            q //= p
    return q == 1


def fmt_exact(v, sig=4):
    """sympy number -> (LaTeX, rounded?). Integers and short decimals exactly; small-denominator fractions as fractions."""
    if isinstance(v, sp.Rational) or (hasattr(v, "is_Rational") and v.is_Rational):
        v = sp.Rational(v)
        if v.q == 1:
            if abs(v.p) < 10 ** 7:
                return str(v.p), False
            return fmt(v, sig=max(sig, 4)), True
        if is_finite_decimal(v):
            s = str(sp.N(v, 20))
            if "e" not in s:
                s = s.rstrip("0").rstrip(".")
                digits = len(s.replace("-", "").replace(".", "").lstrip("0"))
                if digits <= 6 and 1e-3 <= abs(float(v)) < 1e5:
                    return s, False
        if v.q <= 20 and abs(v.p) < 1000:
            sign = "-" if v < 0 else ""
            return sign + r"\tfrac{%d}{%d}" % (abs(v.p), v.q), False
        return fmt(v, sig), True
    return fmt(v, sig), True


def same_number(a, b, rel=1e-9):
    a, b = float(a), float(b)
    return abs(a - b) <= rel * max(abs(a), abs(b), 1e-300)
