"""Reference specs for the 10 v1 drafts (authored by Claude from each draft's own stem/options, so the v2 deterministic
gates can be applied retroactively), and the four small edits (kept separate from the originals)."""
import copy, json
M = lambda n, v, u, ins, unc=None, kind="measured": {"name": n, "value": v, "unit": u, "instrument": ins, "unc": unc, "kind": kind}
SPEC = {
"PHY-UM-01": {"kind": "classify", "target": "base_quantity", "option_values": None, "correct": 0,
   "option_items": [["luminous intensity", "amount of substance", "thermodynamic temperature", "electric current"],
                    ["candela", "mole", "kelvin", "ampere"], ["metre", "kilogram", "second", "candela"],
                    ["length", "kilogram", "time", "electric current"]]},
"PHY-UM-02": {"kind": "dim_equal_choice", "correct": 3, "option_pairs": [
    [{"specific heat capacity": 1}, {"latent heat per unit mass": 1}], [{"power": 1}, {"work": 1}],
    [{"impulse": 1}, {"force": 1}], [{"pressure": 1}, {"momentum": 1, "area": -1, "time": -1}]]},
"PHY-UM-03": {"kind": "unit_scale", "value": "4.80e3", "dims": {"M": 1, "L": -3}, "new_units": {"M": "0.05", "L": "0.2"},
   "option_values": [19200, 3840, 768, 307200], "correct": 2, "plausibility": [{"what": "solid_density_kg_m3", "value": 4800}]},
"PHY-UM-05": {"kind": "sig_figs", "correct": 0, "items": [{"label": "P", "literal": "0.006030"}, {"label": "Q", "exact": True},
    {"label": "R", "literal": "6000"}, {"label": "S", "literal": "5.010e2"}],
   "option_values": [[4, "exact", 1, 4], [6, 2, 4, 4], [4, 2, 4, 4], [7, 2, 4, 4]]},
"PHY-UM-06": {"kind": "round_rule", "values": ["6.245", "6.285"], "sig_figs": 3, "rule": "half_even", "correct": 0,
   "option_values": [["6.24", "6.28"], ["6.25", "6.29"], ["6.24", "6.29"], ["6.25", "6.28"]],
   "measurements": [M("d1", 6.245, "cm", "screw_gauge"), M("d2", 6.285, "cm", "screw_gauge")]},
"PHY-UM-12": {"kind": "order_of_magnitude", "expr": "150*1000/0.022", "threshold": 5, "option_values": [5, 6, 7, 8], "correct": 2,
   "plausibility": [{"what": "rice_grain_mass_g", "value": 0.022}, {"what": "bulk_food_mass_kg", "value": 150}]},
"PHY-UM-09": {"kind": "abs_uncertainty", "terms": [{"value": 68.5, "unc": 0.4, "sign": 1}, {"value": 53.4, "unc": 0.3, "sign": 1},
    {"value": 6.2, "unc": 0.2, "sign": -1}], "option_values": [[115.7, 0.5], [115.7, 0.7], [115.7, 0.9], [115.7, 0.3]], "correct": 2,
   "measurements": [M("L1", 68.5, "cm", "metre_scale", 0.4), M("L2", 53.4, "cm", "metre_scale", 0.3), M("Lo", 6.2, "cm", "metre_scale", 0.2)]},
"PHY-UM-10": {"kind": "frac_error", "measured": [{"name": "m", "value": "342.0", "unc": "0.5"}, {"name": "l", "value": "12.00", "unc": "0.02"},
    {"name": "b", "value": "8.00", "unc": "0.02"}, {"name": "t", "value": "0.50", "unc": "0.01"}],
   "exponents": {"m": 1, "l": -1, "b": -1, "t": -1}, "option_values": [[7.13, 0.55], [7.13, 0.011], [7.13, 0.18], [7.13, 3.92]], "correct": 2,
   "plausibility": [{"what": "plastic_density_kg_m3", "value": 7125}],
   "measurements": [M("m", 342.0, "g", "digital_balance", 0.5), M("l", 12.00, "cm", "vernier_caliper", 0.02),
                    M("b", 8.00, "cm", "vernier_caliper", 0.02), M("t", 0.50, "cm", "screw_gauge", 0.01)]},
"PHY-UM-16": {"kind": "power_law", "target": "speed", "factors": ["surface tension", "density", "length"], "correct": 2,
   "option_values": [["1/2", "-1/2", "-1/2"]] * 4},
"PHY-UM-19": {"kind": "assertion_reason", "correct": 1, "shared_quantities": [], "bridge": "",
   "assertion": {"truth": True, "atoms": [{"type": "dim_homogeneous", "terms": [{"mass": .5, "spring constant": -.5}, {"time": 1}], "expected": True}]},
   "reason": {"truth": True, "atoms": [{"type": "dim_equal", "a": {"pressure": 1}, "b": {"energy density": 1}, "expected": True}]},
   "relation_R_explains_A": False},
}
RULE_LEVEL = {"PHY-UM-01": "L1", "PHY-UM-05": "L1", "PHY-UM-02": "L2", "PHY-UM-03": "L2", "PHY-UM-06": "L2", "PHY-UM-12": "L2",
              "PHY-UM-09": "L3", "PHY-UM-10": "L3", "PHY-UM-19": "L3", "PHY-UM-16": "L4"}

def edited(rid, d):
    """The four small edits. Returns (edited_draft, spec_for_edited, change_log) or None if the item is unchanged."""
    e = copy.deepcopy(d); sp = copy.deepcopy(SPEC[rid])
    if rid == "PHY-UM-02":
        e["stem"] = "Which one of the following pairs of physical quantities has the same dimensional formula?"
        e["options"] = ["Specific heat capacity and specific latent heat", "Power and work", "Impulse and force",
                        "Pressure, and linear momentum transferred per unit area per unit time"]
        e["assumptions"] = ["Dimensions are compared in $[M]$, $[L]$, $[T]$, $[K]$; only exponents matter.",
                            "Specific heat capacity is heat per unit mass per unit temperature rise; specific latent heat is heat per unit mass; power is work per unit time; impulse is force times time interval; pressure is force per unit area."]
        log = "Stem shortened to one sentence; definitions moved to assumptions; option D reworded to a plain phrase."
    elif rid == "PHY-UM-05":
        e["options"] = ["$P = 4,\\ Q = \\text{exact},\\ R = 1,\\ S = 4$", "$P = 6,\\ Q = 2,\\ R = 4,\\ S = 4$",
                        "$P = 4,\\ Q = \\text{exact},\\ R = 4,\\ S = 3$", "$P = 3,\\ Q = 2,\\ R = 1,\\ S = 4$"]
        e["distractor_rationales"] = ["Correct: leading zeros do not count; the zero in 6030 after the 3 is a trailing zero after the decimal point; 20 is counted exactly; the integer 6000 has one significant figure by the stated convention.",
            "Counts the leading zeros of $P$ and the trailing zeros of $R$, and gives the counted number 20 two significant figures.",
            "Counts the placeholder zeros in $R=6000$ and drops the trailing zero of $5.010$.",
            "Drops the trailing zero after the decimal point in $P$ and gives the counted number 20 two significant figures."]
        sp["option_values"] = [[4, "exact", 1, 4], [6, 2, 4, 4], [4, "exact", 4, 3], [3, 2, 1, 4]]
        log = "Options rebuilt so 'exact' and '2' each appear in two options (no cue); each wrong option now has a named counting error."
    elif rid == "PHY-UM-06":
        e["stem"] = ("A student measures the diameter of each of two wires four times with a screw gauge of least count $0.01\\,\\text{mm}$. "
                     "The calculator shows the mean diameters as exactly $d_1 = 6.245\\,\\text{mm}$ and $d_2 = 6.285\\,\\text{mm}$. "
                     "Using only the round-half-to-even rule given in the assumptions, what are the means reported to three significant figures?")
        e["options"] = [o.replace("cm", "mm") for o in d["options"]]
        e["assumptions"] = [a.replace("cm", "mm") for a in d["assumptions"]]
        e["solution_steps"] = [s.replace("cm", "mm") for s in d["solution_steps"]]
        sp["measurements"] = [M("d1", 6.245, "mm", "screw_gauge", kind="derived_mean"), M("d2", 6.285, "mm", "screw_gauge", kind="derived_mean")]
        sp["plausibility"] = [{"what": "wire_diameter_mm", "value": 6.245}]
        log = "Unit changed from cm to mm (a 6 cm 'wire' is not a screw-gauge measurement); the values are now means of four readings shown by a calculator, so three decimals are legitimate."
    elif rid == "PHY-UM-10":
        e["options"] = ["$7.13 \\pm 0.55\\ \\text{g cm}^{-3}$", "$7.13 \\pm 0.14\\ \\text{g cm}^{-3}$",
                        "$7.13 \\pm 0.18\\ \\text{g cm}^{-3}$", "$7.13 \\pm 0.026\\ \\text{g cm}^{-3}$"]
        e["distractor_rationales"] = ["Adds the absolute errors of all four quantities even though they have different units and sizes.",
            "Combines the fractional errors in quadrature (the statistical rule) instead of adding them.",
            "Correct: fractional errors add to 2.56%; $7.125 \\times 0.0256 = 0.18$.",
            "Reports the fractional error 0.0256 as if it were the absolute error in $\\text{g cm}^{-3}$."]
        sp["option_values"] = [[7.13, 0.55], [7.13, 0.14], [7.13, 0.18], [7.13, 0.026]]
        log = "Option C no longer carries an extra clause; the weak 0.011 option is replaced by the quadrature mistake; 3.92 replaced by fractional-as-absolute."
    else:
        return None
    e["status"] = "edited_from_v1_unreviewed"
    return e, sp, log


def round2(rid, d_edited, spec):
    """Second-round edits prompted by the v2 gates (kept apart from the four requested edits)."""
    import copy
    e = copy.deepcopy(d_edited); sp = copy.deepcopy(spec)
    if rid == "PHY-UM-10":
        e["stem"] = e["stem"].replace("recycled plastic", "cast zinc")
        sp["plausibility"] = [{"what": "metal_density_kg_m3", "value": 7125}]
        return e, sp, "Material changed from recycled plastic (1-1.5 g cm^-3) to cast zinc (7.1 g cm^-3): the computed density was unphysical for the stated material."
    if rid == "PHY-UM-09":
        e["options"][3] = "$115.7 \\pm 0.54\\ \\text{cm}$"
        e["distractor_rationales"] = list(e.get("distractor_rationales", ["", "", "", ""]))
        e["distractor_rationales"][3] = "Combines the three uncertainties in quadrature (0.54), not the worst-case sum the question asks for."
        sp["option_values"] = [[115.7, 0.5], [115.7, 0.7], [115.7, 0.9], [115.7, 0.54]]
        return e, sp, "Option D (+/-0.3) came from no coherent mistake; replaced by the quadrature result 0.54."
    return None
