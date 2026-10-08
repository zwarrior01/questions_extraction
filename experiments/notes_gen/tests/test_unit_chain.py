"""unit_chain checks: arithmetic and cancelling (Python) plus equal-quantity factors (math-quantity.js via seetools.js).

    .venv/bin/python -m pytest experiments/notes_gen/tests -q
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import notes_core as nc  # noqa: E402


def q(value, unit):
    return {"value": value, "unit": unit}


def chain(start, factors, result):
    return {"start": q(*start), "factors": [{"num": q(*n), "den": q(*d)} for n, d in factors], "result": q(*result)}


def problems(d):
    note = {"subtopics": [{"blocks": [{"id": "b1", "type": "para", "text": "x", "see": [{"type": "unit_chain", "data": d}]}]}]}
    return nc.see_problems(note)


def test_reported_wrong_factor_is_rejected():
    # 1 m × (2 cm / 1 m) = 2 cm: arithmetic and cancelling are fine, but 2 cm is not 1 m
    ps = problems(chain((1, "m"), [((2, "cm"), (1, "m"))], (2, "cm")))
    assert any("2 cm is not equal to 1 m" in p and "1 m = 100 cm" in p for p in ps), ps
    assert any("1 m is not the same amount as 2 cm" in p for p in ps), ps


@pytest.mark.parametrize("d", [
    chain((60, "cm"), [((1, "m"), (100, "cm"))], (0.6, "m")),
    chain((18, "km h^-1"), [((1000, "m"), (1, "km")), ((1, "h"), (3600, "s"))], (5, "m s^-1")),        # km/h → m/s
    chain((72, "km h^-1"), [((1000, "m"), (1, "km")), ((1, "h"), (3600, "s"))], (20, "m s^-1")),
    chain((20, "m s^-1"), [((1, "km"), (1000, "m")), ((3600, "s"), (1, "h"))], (72, "km h^-1")),       # and back
    chain((2, "L"), [((1000, "cm^3"), (1, "L")), ((1, "m^3"), (1000000, "cm^3"))], (0.002, "m^3")),
    chain((3, "in"), [((2.54, "cm"), (1, "in"))], (7.62, "cm")),
    chain((2, "day"), [((24, "h"), (1, "day")), ((60, "min"), (1, "h")), ((60, "s"), (1, "min"))], (172800, "s")),
    chain((1, "g cm^-3"), [((1000, "kg"), (1000000, "g")), ((1000000, "cm^3"), (1, "m^3"))], (1000, "kg m^-3")),
])
def test_valid_conversions_pass(d):
    assert problems(d) == []


def test_factor_mixing_kinds_of_quantity():
    ps = problems(chain((36, "g"), [((1, "mol"), (18, "g"))], (2, "mol")))
    assert any("same kind of quantity" in p for p in ps), ps


def test_unsupported_unit_is_named():
    ps = problems(chain((1, "furlong"), [((201.168, "m"), (1, "furlong"))], (201.168, "m")))
    assert any("'furlong' is not a unit the quantity engine knows" in p for p in ps), ps


def test_celsius_is_not_a_factor_conversion():
    ps = problems(chain((25, "°C"), [((1, "K"), (1, "°C"))], (25, "K")))
    assert any("offset scale" in p for p in ps), ps


def test_wrong_arithmetic_still_caught():
    ps = problems(chain((60, "cm"), [((1, "m"), (100, "cm"))], (6, "m")))
    assert any("the factors give 0.6, not 6" in p for p in ps), ps


def test_missing_node_fails_loudly(monkeypatch):
    def boom(*a, **k):
        raise FileNotFoundError("node")
    monkeypatch.setattr(nc.subprocess, "run", boom)
    ps = problems(chain((60, "cm"), [((1, "m"), (100, "cm"))], (0.6, "m")))
    assert any("could not run the quantity engine" in p for p in ps), ps
