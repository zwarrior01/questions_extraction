"""The chemistry arithmetic (frontend/notes/chem-core.js, run through seetools.js) on representative cases with known
answers: ions, hydrates, brackets, balancing (fractions, ionic, written coefficients), mass overrides, empirical
formulas, and electron configurations, keeping the Aufbau ("ideal") filling apart from the real ground state.

    .venv/bin/python -m pytest experiments/notes_gen/tests -q
"""
import json
import os
import subprocess

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def js(*calls):
    out = subprocess.run(["node", os.path.join(HERE, "seetools.js"), "chem", "-"], input=json.dumps([{"fn": f, "args": a} for f, a in calls]),
                         capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


def value(fn, *args):
    r = js((fn, list(args)))[0]
    assert r["ok"], r
    return r["value"]


def error(fn, *args):
    r = js((fn, list(args)))[0]
    assert not r["ok"], r
    return r["error"]


PARSE = {
    "Ca(OH)2": {"Ca": 1, "O": 2, "H": 2},
    "CuSO4.5H2O": {"Cu": 1, "S": 1, "O": 9, "H": 10},           # hydrate with "."
    "CuSO4·5H2O": {"Cu": 1, "S": 1, "O": 9, "H": 10},           # and with "·"
    "Al2(SO4)3": {"Al": 2, "S": 3, "O": 12},
    "K4[Fe(CN)6]": {"K": 4, "Fe": 1, "C": 6, "N": 6},           # nested brackets
    "SO4^2-": {"S": 1, "O": 4, "+": -2},                         # ions: charge under "+"
    "Fe^3+": {"Fe": 1, "+": 3},
    "NH4^+": {"N": 1, "H": 4, "+": 1},
    "MnO4^-": {"Mn": 1, "O": 4, "+": -1},
    "e-": {"+": -1},                                             # an electron
}


@pytest.mark.parametrize("formula,atoms", PARSE.items())
def test_parse(formula, atoms):
    assert value("parse", formula) == atoms


@pytest.mark.parametrize("formula,masses,expected", [
    ("C2H5OH", None, 46.068),
    ("C6H12O6", None, 180.156),
    ("CuSO4.5H2O", None, 249.679),                            # 63.54 + 32.06 + 9 × 16.00 + 10 × 1.0079
    ("C2H5OH", {"C": 12, "H": 1, "O": 16}, 46.0),                 # the book's rounded atomic masses
    ("NH3", {"NH3": 17.0}, 17.0),                                # a whole formula's molar mass
    ("H2O", {"NH3": 17.0}, 18.015),                              # an override for another formula leaves this one
])
def test_molar_mass(formula, masses, expected):
    assert value("molarMass", formula, masses) == pytest.approx(expected, abs=0.002)


@pytest.mark.parametrize("text,coefficients", [
    ("C3H8 + O2 -> CO2 + H2O", [1, 5, 3, 4]),
    ("C2H6 + O2 -> CO2 + H2O", [2, 7, 4, 6]),
    ("Fe + H2O -> Fe3O4 + H2", [3, 4, 1, 4]),
    ("N2 + H2 -> NH3", [1, 3, 2]),
    ("KMnO4 + HCl -> KCl + MnCl2 + H2O + Cl2", [2, 16, 2, 2, 8, 5]),
    ("MnO4^- + Fe^2+ + H^+ -> Mn^2+ + Fe^3+ + H2O", [1, 5, 8, 1, 5, 4]),   # charge balances too
    ("CuSO4.5H2O -> CuSO4 + H2O", [1, 1, 5]),
    ("2H2 + O2 -> 2H2O", [2, 1, 2]),                                       # written coefficients that balance
    ("C2H6 + 7/2O2 -> 2CO2 + 3H2O", [2, 7, 4, 6]),                         # a written fraction still balances
])
def test_balancing(text, coefficients):
    assert value("equation", text)["coefficients"] == coefficients


def test_written_coefficients_must_balance():
    assert "not balanced" in error("equation", "2H2 + 2O2 -> 2H2O")


def test_no_single_balanced_form():
    assert "no single balanced form" in error("equation", "H2 + O2 -> H2O + H2O2")


def test_unknown_element():
    assert "unknown element" in error("parse", "Xx2O")


def test_mole_ratio():
    assert value("ratio", "N2 + H2 -> NH3", "N2", "NH3") == 2


def test_empirical_and_molecular():
    r = value("empirical", [{"el": "C", "percent": 24.27}, {"el": "H", "percent": 4.07}, {"el": "Cl", "percent": 71.65}], None, 98.96)
    assert (r["formula"], r["multiplier"], r["whole"], r["molecular"]) == ("CH2Cl", 1, [1, 2, 1], "C2H4Cl2")


def test_empirical_needs_whole_numbers():
    assert "whole numbers" in error("empirical", [{"el": "C", "percent": 50}, {"el": "H", "percent": 3.1}, {"el": "O", "percent": 46.9}])


def config_text(c):
    return " ".join(f"{k}{v}" for k, v in c.items())


@pytest.mark.parametrize("el,ideal,ground", [
    ("Cr", "1s2 2s2 2p6 3s2 3p6 4s2 3d4", "1s2 2s2 2p6 3s2 3p6 3d5 4s1"),    # half-filled d
    ("Cu", "1s2 2s2 2p6 3s2 3p6 4s2 3d9", "1s2 2s2 2p6 3s2 3p6 3d10 4s1"),   # full d
    ("Fe", "1s2 2s2 2p6 3s2 3p6 4s2 3d6", "1s2 2s2 2p6 3s2 3p6 4s2 3d6"),    # no exception: the same
])
def test_ideal_and_ground_state_differ_only_for_exceptions(el, ideal, ground):
    i, g = value("idealConfig", el), value("groundConfig", el)
    assert config_text(i) == ideal
    assert sorted(config_text(g).split()) == sorted(ground.split())
    assert value("isException", el) == (ideal != ground)


def test_pd_has_no_5s_electron():
    g = value("groundConfig", "Pd")
    assert g.get("4d") == 10 and not g.get("5s")


# ---- notes_core.see_problems on chemistry explainers: what a model may get wrong is caught ----
def see(type_, data):
    import sys
    sys.path.insert(0, HERE)
    import notes_core as nc
    note = {"subtopics": [{"blocks": [{"id": "b1", "type": "para", "text": "x", "see": [{"type": type_, "data": data}]}]}]}
    return nc.see_problems(note)


@pytest.mark.parametrize("type_,data,expect", [
    ("formula_mass", {"formula": "C2H5OH"}, None),
    ("formula_mass", {"formula": "C2H5OH", "expect": 50}, "gives 46.0"),
    ("formula_mass", {"formula": "C2H5Xx"}, "unknown element"),
    ("empirical", {"composition": [{"el": "C", "percent": 24.27}, {"el": "H", "percent": 4.07}, {"el": "Cl", "percent": 71.65}],
                   "molar_mass": 98.96, "expect": "C2H4Cl2"}, None),
    ("empirical", {"composition": [{"el": "C", "percent": 24.27}, {"el": "H", "percent": 4.07}, {"el": "Cl", "percent": 71.65}],
                   "expect": "C2H5Cl"}, "the data give CH2Cl"),
    ("empirical", {"composition": [{"el": "C", "percent": 40}, {"el": "H", "percent": 6.7}]}, "add to about 100"),
    ("equation", {"equation": "C3H8 + O2 -> CO2 + H2O"}, None),
    ("equation", {"equation": "2H2 + 2O2 -> 2H2O"}, "not balanced"),
    ("reaction_particles", {"equation": "C3H8 + O2 -> CO2 + H2O"}, None),
    ("reaction_particles", {"equation": "C12H22O11 + O2 -> CO2 + H2O"}, "too many to draw"),   # 45 + 12 × 2 = 69 atoms
    ("mole_bridge", {"equation": "CH4 + O2 -> CO2 + H2O", "given": {"formula": "CH4", "amount": 16, "unit": "g"},
                     "find": {"formula": "H2O", "unit": "g"}}, None),
    ("mole_bridge", {"equation": "CH4 + O2 -> CO2 + H2O", "given": {"formula": "CH4", "amount": 16, "unit": "g"},
                     "find": {"formula": "NH3", "unit": "kg"}}, "NH3 is not in the equation"),
    ("mole_bridge", {"equation": "CH4 + O2 -> CO2 + H2O", "given": {"formula": "CH4", "amount": -1, "unit": "g"},
                     "find": {"formula": "H2O", "unit": "g"}}, "positive number"),
    ("limiting", {"equation": "N2 + H2 -> NH3", "amounts": [{"formula": "N2", "amount": 50, "unit": "kg"},
                                                          {"formula": "H2", "amount": 10, "unit": "kg"}]}, None),
    ("limiting", {"equation": "N2 + H2 -> NH3", "amounts": [{"formula": "NH3", "amount": 1, "unit": "mol"}]}, "is not a reactant"),
    ("limiting", {"equation": "N2 + H2 -> NH3", "amounts": [{"formula": "N2", "amount": 1, "unit": "mol"},
                                                          {"formula": "H2", "amount": 3, "unit": "lb"}]}, "unit must be"),
    ("electron_fill", {"element": "Cr"}, None),
    ("electron_fill", {"element": 24}, None),
    ("electron_fill", {"element": "Xx"}, "unknown element"),
])
def test_see_problems_chemistry(type_, data, expect):
    ps = see(type_, data)
    if expect is None:
        assert ps == []
    else:
        assert any(expect in p for p in ps), ps


# ---- known ground states (standard tables), written here, not read from the data the engine uses ----
CORE = {"Ar": "1s2 2s2 2p6 3s2 3p6", "Kr": "1s2 2s2 2p6 3s2 3p6 3d10 4s2 4p6",
        "Xe": "1s2 2s2 2p6 3s2 3p6 3d10 4s2 4p6 4d10 5s2 5p6"}


@pytest.mark.parametrize("el,core,outer", [
    ("Cr", "Ar", "3d5 4s1"), ("Cu", "Ar", "3d10 4s1"),
    ("Nb", "Kr", "4d4 5s1"), ("Mo", "Kr", "4d5 5s1"), ("Ru", "Kr", "4d7 5s1"), ("Rh", "Kr", "4d8 5s1"),
    ("Pd", "Kr", "4d10"), ("Ag", "Kr", "4d10 5s1"),
    ("La", "Xe", "5d1 6s2"), ("Ce", "Xe", "4f1 5d1 6s2"), ("Gd", "Xe", "4f7 5d1 6s2"),
    ("Pt", "Xe", "4f14 5d9 6s1"), ("Au", "Xe", "4f14 5d10 6s1"),
])
def test_exception_ground_states(el, core, outer):
    want = dict((t[:2], int(t[2:])) for t in f"{CORE[core]} {outer}".split())
    assert {k: v for k, v in value("groundConfig", el).items() if v} == want
    assert value("isException", el) is True
    assert value("idealConfig", el) != value("groundConfig", el)


@pytest.mark.parametrize("el,outer", [("Sc", "3d1 4s2"), ("Ti", "3d2 4s2"), ("V", "3d3 4s2"), ("Mn", "3d5 4s2"),
                                      ("Fe", "3d6 4s2"), ("Co", "3d7 4s2"), ("Ni", "3d8 4s2"), ("Zn", "3d10 4s2")])
def test_ordinary_transition_metals_follow_aufbau(el, outer):
    want = dict((t[:2], int(t[2:])) for t in f"{CORE['Ar']} {outer}".split())
    assert {k: v for k, v in value("groundConfig", el).items() if v} == want
    assert value("isException", el) is False
