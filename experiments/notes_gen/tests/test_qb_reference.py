"""The question-bank pilot's independent reference (experiments/qb/reference.py) agrees with every stored instance,
and it would notice a wrong answer, a wrong distractor or a wrongly marked option (tampered copies)."""
import copy
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("qb_reference", ROOT / "experiments" / "qb" / "reference.py")
ref = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ref)
QB = ROOT / "frontend" / "notes" / "data" / "qb"


def load(name):
    return json.loads((QB / name).read_text(encoding="utf-8"))


PROJ_T, VA_T = load("templates/phys11.mip.proj_level.v2.json"), load("templates/phys11.mip.va_dir.v1.json")
PROJ, VA = load("instances/phys11.mip.proj_level.v2.json")["instances"], load("instances/phys11.mip.va_dir.v1.json")["instances"]


def test_reference_agrees_with_every_instance_and_hand_case():
    out = ref.run()
    assert out["failures"] == []
    served = {p["template"] for p in load("instances/index.json")["pools"]}
    assert served <= {p["template"] for p in out["pools"]}          # every served pool is checked (older versions too)
    index = load("instances/index.json")["pools"]
    assert sum(p["instances"] for p in out["pools"] if p["template"] in served) == sum(sum(p["counts"].values()) for p in index)
    assert all(p["hand_cases"] >= 3 for p in out["pools"])


def test_exact_answers_are_the_closed_forms():
    i = next(x for x in PROJ if x["params"]["u"].endswith("km/h"))
    assert ref.check_numerical(PROJ_T, i) == []
    assert ref.speed_ms("72 km/h") == 20 and ref.half_up(ref.Fraction(6, 7), 2) == "0.86"


def test_reference_notices_a_wrong_answer():
    i = copy.deepcopy(PROJ[0])
    n, d = i["answer"]["exact"].split("/")
    i["answer"]["exact"] = f"{int(n) + 1}/{d}"
    assert ref.check_numerical(PROJ_T, i)


def test_reference_notices_a_wrong_distractor():
    i = copy.deepcopy(next(x for x in PROJ if x["variant"] == "find_T"))
    i["wrong_answers"][0]["display"] = i["answer"]["display"]
    errs = ref.check_numerical(PROJ_T, i)
    assert any("equals the answer" in e for e in errs)


def test_reference_notices_a_wrongly_marked_direction():
    i = copy.deepcopy(next(x for x in VA if x["params"].get("phase") == "top"))
    for o in i["steps"][0]["parts"][0]["options"]:
        o["correct"] = o["id"] == "zero"          # "the velocity is zero at the top": the misconception marked right
    assert any(e.startswith("v:") for e in ref.check_concept(VA_T, i))


def test_reference_speed_at_the_top_is_momentary_not_constant():
    for i in (x for x in VA if x["params"].get("phase") == "top"):
        right = next(o["id"] for o in i["steps"][3]["parts"][0]["options"] if o["correct"])
        assert right == "momentary"
        assert ref.check_concept(VA_T, i) == []


def test_reference_notices_tampered_stage2_answers():
    """XY-CONST and PROJ-CONSTRAINED: a wrong angle, a wrongly marked outcome and a wrong position are all caught."""
    pc_t, pc = load("templates/phys11.mip.proj_constrained.v1.json"), load("instances/phys11.mip.proj_constrained.v1.json")["instances"]
    two = copy.deepcopy(next(x for x in pc if x["variant"] == "two_angles"))
    assert ref.check_generic(pc_t, two) == []
    two["answer"]["value"] = 180 - two["values"]["th_low"]          # the 180° − θ slip stored as the answer
    assert ref.check_generic(pc_t, two)
    for variant, part in (("clear", "clears"), ("possible", "how_many")):
        i = copy.deepcopy(next(x for x in pc if x["variant"] == variant))
        assert ref.check_generic(pc_t, i) == []
        opts = i["steps"][-1]["parts"][0]["options"]
        right, wrong = next(o for o in opts if o["correct"]), next(o for o in opts if not o["correct"])
        right["correct"], wrong["correct"] = False, True
        assert ref.check_generic(pc_t, i), f"{variant}: a wrongly marked {part} is caught"
    xy_t, xy = load("templates/phys11.mip.xy_const.v1.json"), load("instances/phys11.mip.xy_const.v1.json")["instances"]
    pos = copy.deepcopy(next(x for x in xy if x["variant"] == "position"))
    assert ref.check_generic(xy_t, pos) == []
    pos["answer"]["value"] += 1
    assert ref.check_generic(xy_t, pos)
