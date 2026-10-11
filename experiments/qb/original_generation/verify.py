"""Independent offline physics checks for original-generation Guided Solve plans."""
from __future__ import annotations

import argparse
import copy
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any


def close(a: float, b: float, dp: int = 2) -> bool:
    return abs(a - b) < 0.5 * 10 ** (-dp) + 1e-9


def number(text: str) -> float:
    match = re.search(r"(?<![A-Za-z])[-+]?\d+(?:\.\d+)?", text.replace(",", ""))
    if not match:
        raise ValueError("option has no numeric value")
    return float(match.group())


def numerical_reference(family: str, p: dict[str, Any]) -> dict[str, float]:
    if family == "vector_projection":
        trig = math.cos if p["axis"] == "x" else math.sin
        return {"component": p["magnitude"] * trig(math.radians(p["angle_deg"]))}
    if family == "resultant_components":
        rx, ry = p["Ax"] + p["Bx"], p["Ay"] + p["By"]
        return {"Rx": rx, "Ry": ry, "R": math.hypot(rx, ry)}
    if family == "average_velocity_2d":
        if p["dt"] <= 0:
            raise ValueError("non-positive elapsed time")
        dx, dy = p["x1"] - p["x0"], p["y1"] - p["y0"]
        return {"dx": dx, "dy": dy, "vavg": math.hypot(dx, dy) / p["dt"]}
    if family == "constant_acceleration_2d":
        if p["t"] <= 0:
            raise ValueError("non-positive elapsed time")
        vx, vy = p["ux"] + p["ax"] * p["t"], p["uy"] + p["ay"] * p["t"]
        return {"vx": vx, "vy": vy, "v": math.hypot(vx, vy)}
    raise ValueError("no numerical reference for " + family)


def option_reference(family: str, p: dict[str, Any], rule: str) -> float:
    r = numerical_reference(family, p)
    if rule == "correct":
        return r[list(r)[-1]]
    if family == "vector_projection":
        component = r["component"]
        other = p["magnitude"] * (math.sin if p["axis"] == "x" else math.cos)(math.radians(p["angle_deg"]))
        return {"swap_sine_cosine": other, "drop_sign": abs(component), "reverse_sign": -component,
                "use_full_magnitude": p["magnitude"]}[rule]
    if family == "resultant_components":
        rx, ry = r["Rx"], r["Ry"]
        return {"add_component_magnitudes": abs(rx) + abs(ry),
                "subtract_component_squares": math.sqrt(abs(rx * rx - ry * ry)),
                "add_input_magnitudes": math.hypot(p["Ax"], p["Ay"]) + math.hypot(p["Bx"], p["By"])}[rule]
    if family == "average_velocity_2d":
        dx, dy = r["dx"], r["dy"]
        return {"use_manhattan_path": (abs(dx) + abs(dy)) / p["dt"],
                "omit_time_division": math.hypot(dx, dy), "use_x_change_only": abs(dx) / p["dt"]}[rule]
    if family == "constant_acceleration_2d":
        vx, vy = r["vx"], r["vy"]
        return {"keep_initial_speed": math.hypot(p["ux"], p["uy"]),
                "add_final_components": abs(vx) + abs(vy),
                "forget_time_factor": math.hypot(p["ux"] + p["ax"], p["uy"] + p["ay"])}[rule]
    raise ValueError("unknown distractor rule")


def claim_truth(family: str, claim: str, p: dict[str, Any]) -> bool:
    if family == "ucm_reasoning":
        fixed = {"speed_constant": True, "velocity_constant": False, "acceleration_inward": True,
                 "acceleration_zero": False, "velocity_perpendicular_radius": True,
                 "acceleration_parallel_velocity": False, "acceleration_direction_changes": True,
                 "double_speed_quadruples_acceleration": True, "angular_speed_is_v_over_r": True,
                 "larger_radius_increases_acceleration_at_fixed_speed": False}
        return fixed[claim]
    a, b = math.radians(p["theta1"]), math.radians(p["theta2"])
    values = {
        "ranges_equal": math.isclose(math.sin(2 * a), math.sin(2 * b), abs_tol=1e-9),
        "range_1_greater": math.sin(2 * a) > math.sin(2 * b),
        "range_2_greater": math.sin(2 * b) > math.sin(2 * a),
        "height_1_greater": math.sin(a) ** 2 > math.sin(b) ** 2,
        "height_2_greater": math.sin(b) ** 2 > math.sin(a) ** 2,
        "heights_equal": math.isclose(math.sin(a) ** 2, math.sin(b) ** 2, abs_tol=1e-9),
        "time_1_greater": math.sin(a) > math.sin(b),
        "time_2_greater": math.sin(b) > math.sin(a),
        "apex_speed_1_greater": math.cos(a) > math.cos(b),
        "apex_speed_2_greater": math.cos(b) > math.cos(a),
    }
    return values[claim]


def structural_check(plan: dict[str, Any]) -> None:
    from backend.services.exemplar_interactive import validate_plan
    scrubbed = copy.deepcopy(plan)
    for step in scrubbed["steps"]:
        step["figures"] = []
    validate_plan(scrubbed)


def verify_item(item: dict[str, Any]) -> dict[str, Any]:
    plan, analysis = item["plan"], item["analysis"]
    family, params = analysis["family"], analysis["params"]
    errors: list[str] = []
    try:
        structural_check(plan)
    except Exception as error:
        errors.append("structure: " + str(error))
    if plan["kind"] == "decision":
        expected = [k for k, claim in enumerate(analysis["claim_ids"]) if claim_truth(family, claim, params)]
        if plan["steps"][0]["correct_indices"] != expected:
            errors.append("conceptual truth indices disagree with independent rules")
        if len(set(plan["steps"][0]["choices"])) != len(plan["steps"][0]["choices"]):
            errors.append("duplicate conceptual options")
        return {"id": item["id"], "kind": "decision", "computational_status": "passed" if not errors else "failed",
                "judgement_status": "requires_human_review", "errors": errors}

    try:
        refs = numerical_reference(family, params)
    except Exception as error:
        return {"id": item["id"], "kind": "numerical", "computational_status": "failed", "errors": [str(error)]}
    expected_units = {"vector_projection": [params.get("unit", "N")], "resultant_components": ["N", "N", "N"],
                      "average_velocity_2d": ["m", "m", "m/s"],
                      "constant_acceleration_2d": ["m/s", "m/s", "m/s"]}[family]
    for step, unit in zip(plan["steps"], expected_units):
        ref = refs[step["target"]]
        if not close(step["expected"], ref):
            errors.append(f"{step['target']}: expected {step['expected']} vs reference {ref}")
        if step["unit"] != unit:
            errors.append(f"{step['target']}: unit {step['unit']} vs {unit}")
        if math.copysign(1, step["expected"]) != math.copysign(1, ref) and ref != 0:
            errors.append(f"{step['target']}: sign mismatch")
        shown = re.findall(r"=\s*([-+]?\d+(?:\.\d+)?)", step["worked"][-1])
        if not shown or not close(float(shown[-1]), ref):
            errors.append(f"{step['target']}: worked result does not show stored answer")
        seen_mistakes = set()
        for mistake in step["mistakes"]:
            if round(mistake["value"], 2) == round(step["expected"], 2):
                errors.append(f"{step['target']}: wrong method coincides with answer")
            if round(mistake["value"], 2) in seen_mistakes:
                errors.append(f"{step['target']}: repeated mistake value")
            seen_mistakes.add(round(mistake["value"], 2))
    final = plan["steps"][-1]
    option_values = [number(x) for x in plan["independent"]["choices"]]
    if len(set(round(x, 2) for x in option_values)) != 4:
        errors.append("final options are not unique at stated precision")
    rules = analysis["option_rules"]
    correct_index = next(k for k, value in enumerate(rules) if value["rule"] == "correct")
    if plan["independent"]["correct_indices"] != [correct_index] or not close(option_values[correct_index], refs[final["target"]]):
        errors.append("final correct option disagrees with reference")
    for got, declared in zip(option_values, rules):
        ref = option_reference(family, params, declared["rule"])
        if not close(got, ref):
            errors.append(f"option rule {declared['rule']} gives {ref}, stored {got}")
    if plan["asked"][0]["expected"] != final["expected"] or plan["asked"][0]["unit"] != final["unit"]:
        errors.append("asked quantity does not match final step")
    for step in plan["steps"]:
        for fig in step["figures"]:
            vector = fig["params"]["vectors"][0]
            if family != "vector_projection" or vector["magnitude"] != params["magnitude"] or vector["angle"] != params["angle_deg"]:
                errors.append("figure parameters disagree with supplied data")
    return {"id": item["id"], "kind": "numerical", "computational_status": "passed" if not errors else "failed",
            "checks": ["answers", "intermediates", "distractors", "units", "signs", "domains", "rounding", "option_uniqueness", "mistake_collision", "figure_parameters"],
            "errors": errors}


def verify(bank: dict[str, Any]) -> dict[str, Any]:
    items = [verify_item(item) for item in bank["items"]]
    return {"schema": "qx-original-verification/v1", "status": "in_review", "items": items,
            "summary": {"items": len(items), "computational_passed": sum(x["computational_status"] == "passed" for x in items),
                        "computational_failed": sum(x["computational_status"] == "failed" for x in items),
                        "numerical": sum(x["kind"] == "numerical" for x in items),
                        "decision": sum(x["kind"] == "decision" for x in items),
                        "conceptual_human_review_required": sum(x.get("judgement_status") == "requires_human_review" for x in items),
                        "families": dict(Counter(x["analysis"]["family"] for x in bank["items"]))}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bank", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = verify(json.loads(args.bank.read_text()))
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(result["summary"], ensure_ascii=False))
    if result["summary"]["computational_failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
