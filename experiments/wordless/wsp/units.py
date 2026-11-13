"""Units for the wordless solver (pint). Textbook-style unit strings in, pint units out, LaTeX for display.

Unit strings follow the textbook: units separated by spaces, powers with ^ ("m s^-2", "kg m^-3", "N m^-1"),
or with / ("m/s^2", "g/mol", "km/h"). Also accepted: Å, °C, °, µ, unicode superscripts (m⁻³).
"""
import re
import pint

UREG = pint.UnitRegistry()
UREG.define("kmole = 1000 * mole")
# textbooks turn calories into joules through the mechanical equivalent J (4.2 J cal^-1), which questions give as
# data: a calorie is its own kind of quantity here (pint's built-in 1 cal = 4.184 J would make J = 4.2 J cal^-1 a pure 1.0)
UREG.define("heatcal = [heat]")
UREG.define("kheatcal = 1000 * heatcal")
Q_ = UREG.Quantity

_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")


class UnitError(ValueError):
    pass


def norm_unit(s):
    """textbook unit string -> pint expression ('' = dimensionless)"""
    s = (s or "").strip()
    if s in ("", "1", "-", "none", "dimensionless"):
        return ""
    s = (s.replace("Å", " angstrom ").replace("°C", " degC ").replace("℃", " degC ").replace("°", " degree ")
          .replace("µ", "u").replace("μ", "u").replace("·", " ").replace("⋅", " ").replace("×", " ").replace("%", " percent "))
    s = re.sub(r"\b(kcal|kilocalories?)\b", " kheatcal ", s)
    s = re.sub(r"\b(cal|calories?)\b", " heatcal ", s)
    s = re.sub(r"([⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+)", lambda m: "^" + m.group(1).translate(_SUP), s)
    s = s.replace("**", "^")
    s = re.sub(r"\s*\^\s*", "^", s)
    s = re.sub(r"\s*/\s*", "/", s)
    s = re.sub(r"\s*\*\s*", " ", s).strip()
    s = re.sub(r"\s+", "*", s)
    s = s.replace("^", "**")
    return s


def parse_unit(s):
    """-> pint Unit (raises UnitError with a readable message)"""
    n = norm_unit(s)
    if n == "":
        return UREG.dimensionless
    try:
        u = UREG.parse_units(n)
    except Exception as e:  # pint raises several kinds
        raise UnitError(f"cannot read the unit '{s}' ({type(e).__name__}). Write units like 'm s^-2', 'kg m^-3', 'g/mol', 'km/h'.")
    return u


def dims(u):
    return (1 * u).dimensionality


def same_dims(a, b):
    return dims(a) == dims(b)


def pretty_dims(u):
    d = dims(u)
    return str(d) if d else "dimensionless"


# coherent SI units we prefer to show (first match by dimension wins)
PREFERRED = ["N", "Pa", "J", "W", "Hz", "C", "V", "ohm", "T", "Wb", "F", "N/m", "Pa s", "J/mol", "J/(kg K)", "J/kg", "J/K",
             "kg/m^3", "m/s", "m/s^2", "m^2", "m^3", "kg", "m", "s", "mol", "K", "A", "kg/mol", "m^-1", "J s", "kg m/s",
             "N m", "mol^-1", "rad"]
_PREF_UNITS = None


def si_unit_str(u, declared=None):
    """the SI unit string we compute in for a quantity whose unit is u. A declared unit that already is coherent SI
    (Pa s, J kg^-1, Hz, N m^-1 ...) is kept as written: it is what the book shows, and coherent units never need a factor."""
    global _PREF_UNITS
    if _PREF_UNITS is None:
        _PREF_UNITS = [(p, parse_unit(p)) for p in PREFERRED]
    d = dims(u)
    if not d:
        return ""
    if d == dims(UREG.kelvin):                  # a temperature (not "per kelvin": K^-1 also has one dimension)
        return "K"
    if declared and not is_offset(declared) and abs((1 * u).to_base_units().magnitude - 1) < 1e-12:
        return declared.strip()
    for p, pu in _PREF_UNITS:
        if dims(pu) == d:
            return p
    base = (1 * u).to_base_units().units
    return unit_str_from_pint(base)


def unit_str_from_pint(u):
    parts = []
    for name, p in u._units.items():
        sym = str(UREG.get_symbol(name)) if name else name
        parts.append(sym if p == 1 else f"{sym}^{p:g}")
    return " ".join(parts)


def factor(from_s, to_s):
    """magnitude of 1 from-unit expressed in to-units (non-offset units only)"""
    return (1 * parse_unit(from_s)).to(parse_unit(to_s)).magnitude


def is_offset(s):
    n = norm_unit(s)
    return "degC" in n or "degF" in n


def convert_value(x, from_s, to_s):
    """convert a magnitude (float or sympy number) between units; handles °C -> K"""
    fu, tu = parse_unit(from_s), parse_unit(to_s)
    if is_offset(from_s) or is_offset(to_s):
        return Q_(float(x), fu).to(tu).magnitude
    return x * (1 * fu).to(tu).magnitude


# ------------------------------------------------------------------ LaTeX
_TEX_NAMES = {"angstrom": r"\mathring{\mathrm{A}}", "degC": r"^{\circ}\mathrm{C}", "degree": r"^{\circ}", "ohm": r"\Omega",
              "deg": r"^{\circ}", "heatcal": r"\mathrm{cal}", "kheatcal": r"\mathrm{kcal}", "percent": r"\%"}


def unit_tex(s):
    """'kg m^-3' -> \\mathrm{kg\\,m^{-3}}, 'g/mol' -> \\mathrm{g\\,mol^{-1}}, 'km/h' -> \\mathrm{km/h}"""
    s = (s or "").strip()
    if not s or s in ("1", "dimensionless"):
        return ""
    n = norm_unit(s).replace("**", "^")     # 'kg*m^-3', 'g/mol', 'm/s^2'
    out = []

    def one(tok):
        m = re.match(r"^([A-Za-z_]+)(?:\^\(?(-?[\d.]+)\)?)?$", tok)
        if not m:
            return r"\mathrm{" + tok + "}"
        name, p = m.group(1), m.group(2)
        if name in _TEX_NAMES:
            base = _TEX_NAMES[name]
        elif name.startswith("u") and len(name) > 1 and name[1:] in ("m", "s", "g", "A", "mol", "L", "F", "C", "V", "J", "W", "N", "Pa"):
            base = r"\mu\mathrm{" + name[1:] + "}"
        else:
            base = r"\mathrm{" + name + "}"
        return base + ("^{" + p + "}" if p else "")
    # numerator / denominator split on '/', denominators written with negative powers (textbook style)
    pieces = n.split("/")
    num = [t for t in pieces[0].split("*") if t] if pieces[0] else []
    for t in num:
        out.append(one(t))
    for den in pieces[1:]:
        den = den.strip("()")
        for t in [x for x in den.split("*") if x]:
            m = re.match(r"^([A-Za-z_]+)(?:\^\(?(-?[\d.]+)\)?)?$", t)
            if m:
                p = -float(m.group(2) or 1)
                out.append(one(f"{m.group(1)}^{p:g}"))
            else:
                out.append(one(t))
    return r"\,".join(out)
