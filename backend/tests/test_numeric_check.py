import pytest

from backend.services import numeric_check as nc


def test_safe_eval_arithmetic_and_rejects_code():
    assert nc.safe_eval("sqrt(45*10*2)") == pytest.approx(30)
    assert nc.safe_eval("109677*4*(1/4-1/9)") == pytest.approx(60931.67, rel=1e-6)
    assert nc.safe_eval("sind(30)*2") == pytest.approx(1)
    assert nc.safe_eval("2^3") == 8
    for bad in ("__import__('os')", "open('x')", "(1).__class__", "[1,2]", "a+1", "9**999"):
        assert nc.safe_eval(bad) is None


@pytest.mark.parametrize("text,val", [
    ("$20\\,\\text{m}$", 20), ("$\\frac{15}{\\sqrt{2}}\\,\\text{m s}^{-2}$", 15 / 2 ** 0.5),
    ("$4.2 \\times 10^{3}\\,\\text{J}$", 4200), ("60 kg", 60), ("$-2000\\,\\text{N}$", -2000),
    ("$60956 \\text{ cm}^{-1}$", 60956), ("$2\\sqrt{3}$ m", 2 * 3 ** 0.5),
])
def test_number_from_text(text, val):
    assert nc.number_from_text(text) == pytest.approx(val, rel=1e-6)


@pytest.mark.parametrize("text", ["$\\sqrt{\\frac{g}{\\mu r}}$", "$v_0 + \\frac{\\pi F_0 T_0}{4m}$", "Inertia of rest",
                                  "$2mg$", "I and III only"])
def test_symbolic_or_worded_options_are_skipped(text):
    assert nc.number_from_text(text) is None


def _mcq(options, key, calc):
    return {"question_type": "mcq", "design": {"calc": calc},
            "question_data": {"options": options, "correct_answer": key}}


def test_catches_the_he_plus_wrong_key():
    opts = ["$15233 \\text{ cm}^{-1}$", "$60956 \\text{ cm}^{-1}$", "$36568 \\text{ cm}^{-1}$", "$12133 \\text{ cm}^{-1}$"]
    issues = nc.check_item(_mcq(opts, opts[1], "109677*4*(1/4-1/9)"), rel_tol=0.0002)
    assert issues and "60930" in issues[0].replace(",", "") or "6.093e+04" in issues[0]


def test_passes_correct_key_and_flags_duplicate_value_distractor():
    opts = ["$15\\,\\text{m/s}$", "$30\\,\\text{m/s}$", "$21.2\\,\\text{m/s}$", "$45\\,\\text{m/s}$"]
    assert nc.check_item(_mcq(opts, opts[1], "sqrt(45*10*2)")) == []
    dup = ["$30\\,\\text{m/s}$", "$30.0\\,\\text{m/s}$", "$21.2\\,\\text{m/s}$", "$45\\,\\text{m/s}$"]
    assert "also equals" in nc.check_item(_mcq(dup, dup[0], "sqrt(900)"))[0]


def test_fib_numeric_and_non_numeric_items():
    fib = {"question_type": "fib", "design": {"calc": "10**2/(2*2.5)"},
           "question_data": {"blanks": [{"id": "1", "correct": "25"}]}}
    assert "20" in nc.check_item(fib)[0]
    assert nc.check_item({"question_type": "mcq", "design": {"calc": ""}, "question_data": {}}) == []
    assert nc.check_item(_mcq(["a", "b", "c", "d"], "a", "2+2")) == []
