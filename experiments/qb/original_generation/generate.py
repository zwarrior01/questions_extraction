"""Generate original, source-isolated Guided Solve plans with Muse.

The paid request accepts only the checked-in abstract profile and this module's
original case catalogue. Source questions are intentionally not an argument.
Muse writes presentation prose; all connected numerical values are calculated
once here and independently recomputed by verify.py.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import random
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
PROFILE = HERE / "chapter-profile.json"
MODEL = "muse-spark-1.3-contributor"
PRICE_IN = 0.10
PRICE_OUT = 0.20
DEFAULT_CAP = 0.10
MAX_OUTPUT_TOKENS = 18_000


def rounded(value: float, dp: int = 2) -> float:
    return float(f"{value:.{dp}f}")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n")


def private_output(path: Path) -> Path:
    path = path.resolve()
    if path.is_relative_to(ROOT):
        raise ValueError("Raw generation output must stay outside the repository")
    path.mkdir(parents=True, exist_ok=True)
    return path


def _vector_cases() -> list[dict[str, Any]]:
    rows = [
        ("drone-tether", "a tether force on a hovering inspection drone", 24, 60, "x", "N", "foundational"),
        ("stage-cable", "the force in a cable supporting a movable stage light", 30, 120, "x", "N", "intermediate"),
        ("test-sled", "a force applied to a low-friction laboratory sled", 20, 210, "y", "N", "intermediate"),
        ("sail-sensor", "the force recorded by a sensor on a model sail", 28, 300, "y", "N", "intermediate"),
        ("winch-line", "the pull of a winch line during a controlled load test", 25, 150, "x", "N", "intermediate"),
    ]
    out = []
    for slug, cue, magnitude, angle, axis, unit, difficulty in rows:
        rad = math.radians(angle)
        component = magnitude * (math.cos(rad) if axis == "x" else math.sin(rad))
        swapped = magnitude * (math.sin(rad) if axis == "x" else math.cos(rad))
        options = [
            {"rule": "correct", "value": rounded(component)},
            {"rule": "swap_sine_cosine", "value": rounded(swapped)},
            {"rule": "drop_sign", "value": rounded(abs(component))},
            {"rule": "use_full_magnitude", "value": rounded(magnitude)},
        ]
        # When dropping the sign would coincide with the answer, use the opposite sign.
        if options[2]["value"] == options[0]["value"]:
            options[2] = {"rule": "reverse_sign", "value": rounded(-component)}
        out.append({
            "id": f"og-mip-vector-projection-{slug}", "family": "vector_projection",
            "context_cue": cue, "difficulty_estimate": difficulty,
            "params": {"magnitude": magnitude, "angle_deg": angle, "axis": axis, "unit": unit},
            "derived": {"component": component, "other_component": swapped}, "options": options,
        })
    return out


def _resultant_cases() -> list[dict[str, Any]]:
    rows = [
        ("robot-platform", "two calibrated actuators moving a test platform", 6, 8, 3, -4),
        ("wind-tunnel", "two measured forces on a wind-tunnel model", -5, 12, 9, 0),
        ("warehouse-tug", "two floor tugs pulling a loaded pallet", 7, -2, -4, -6),
        ("camera-rig", "two control cables on a suspended camera rig", -8, -6, 2, 15),
        ("sensor-carriage", "two motors driving an instrument carriage", 12, 5, -5, 7),
    ]
    out = []
    for slug, cue, ax, ay, bx, by in rows:
        rx, ry = ax + bx, ay + by
        result = math.hypot(rx, ry)
        options = [
            {"rule": "correct", "value": rounded(result)},
            {"rule": "add_component_magnitudes", "value": rounded(abs(rx) + abs(ry))},
            {"rule": "subtract_component_squares", "value": rounded(math.sqrt(abs(rx * rx - ry * ry)))},
            {"rule": "add_input_magnitudes", "value": rounded(math.hypot(ax, ay) + math.hypot(bx, by))},
        ]
        out.append({
            "id": f"og-mip-resultant-{slug}", "family": "resultant_components",
            "context_cue": cue, "difficulty_estimate": "intermediate",
            "params": {"Ax": ax, "Ay": ay, "Bx": bx, "By": by, "unit": "N"},
            "derived": {"Rx": rx, "Ry": ry, "R": result}, "options": options,
        })
    return out


def _average_velocity_cases() -> list[dict[str, Any]]:
    rows = [
        ("floor-robot", "an indoor mapping robot moving between two marked coordinates", 2, 1, 8, 9, 2),
        ("water-probe", "a remotely operated water probe tracked on a coordinate grid", -3, 4, 9, -1, 13),
        ("camera-drone", "a camera drone repositioning over a surveyed field", 5, -2, -3, 13, 17),
        ("lab-carriage", "an automated laboratory carriage following a curved route", -4, -6, 17, 14, 29),
        ("rescue-beacon", "a training beacon carried between two mapped points", 10, 3, -14, -4, 5),
    ]
    out = []
    for slug, cue, x0, y0, x1, y1, dt in rows:
        dx, dy = x1 - x0, y1 - y0
        displacement = math.hypot(dx, dy)
        speed = displacement / dt
        options = [
            {"rule": "correct", "value": rounded(speed)},
            {"rule": "use_manhattan_path", "value": rounded((abs(dx) + abs(dy)) / dt)},
            {"rule": "omit_time_division", "value": rounded(displacement)},
            {"rule": "use_x_change_only", "value": rounded(abs(dx) / dt)},
        ]
        out.append({
            "id": f"og-mip-average-velocity-{slug}", "family": "average_velocity_2d",
            "context_cue": cue, "difficulty_estimate": "intermediate",
            "params": {"x0": x0, "y0": y0, "x1": x1, "y1": y1, "dt": dt},
            "derived": {"dx": dx, "dy": dy, "vavg": speed}, "options": options,
        })
    return out


def _constant_acceleration_cases() -> list[dict[str, Any]]:
    rows = [
        ("air-table", "a puck on an air table with independently controlled horizontal accelerations", 2, 1, 1, 1, 3),
        ("charged-bead", "a charged bead moving in a region with constant in-plane acceleration", -4, 1, 3, 2, 2),
        ("test-capsule", "a test capsule whose planar velocity is logged during a short manoeuvre", 5, -2, -1, 3, 2),
        ("drawing-head", "a plotting head accelerating across a large horizontal board", -2, -1, -2, 2, 2),
        ("ice-drone", "a small instrument sled moving over level ice", 1, 5, 2, -1, 4),
    ]
    out = []
    for slug, cue, ux, uy, ax, ay, duration in rows:
        vx, vy = ux + ax * duration, uy + ay * duration
        speed = math.hypot(vx, vy)
        options = [
            {"rule": "correct", "value": rounded(speed)},
            {"rule": "keep_initial_speed", "value": rounded(math.hypot(ux, uy))},
            {"rule": "add_final_components", "value": rounded(abs(vx) + abs(vy))},
            {"rule": "forget_time_factor", "value": rounded(math.hypot(ux + ax, uy + ay))},
        ]
        out.append({
            "id": f"og-mip-constant-accel-{slug}", "family": "constant_acceleration_2d",
            "context_cue": cue, "difficulty_estimate": "intermediate",
            "params": {"ux": ux, "uy": uy, "ax": ax, "ay": ay, "t": duration},
            "derived": {"vx": vx, "vy": vy, "v": speed}, "options": options,
        })
    return out


def _projectile_comparison_cases() -> list[dict[str, Any]]:
    rows = [
        ("training-balls", "two foam balls launched by the same classroom launcher", 30, 60,
         ["ranges_equal", "height_1_greater", "time_2_greater", "apex_speed_1_greater"]),
        ("water-jets", "two brief water jets from one adjustable nozzle", 20, 40,
         ["range_2_greater", "height_2_greater", "time_1_greater", "apex_speed_1_greater"]),
        ("simulation-points", "two markers in a projectile-motion simulation", 70, 40,
         ["range_1_greater", "height_1_greater", "time_1_greater", "apex_speed_2_greater"]),
        ("tabletop-launcher", "two soft pellets from a tabletop teaching launcher", 30, 45,
         ["range_2_greater", "heights_equal", "time_2_greater", "apex_speed_1_greater"]),
        ("garden-jets", "two low-pressure garden jets tested at the same outlet speed", 60, 75,
         ["range_1_greater", "height_2_greater", "time_2_greater", "apex_speed_1_greater"]),
    ]
    truth = {
        "ranges_equal": lambda a, b: math.isclose(math.sin(math.radians(2 * a)), math.sin(math.radians(2 * b)), abs_tol=1e-9),
        "range_1_greater": lambda a, b: math.sin(math.radians(2 * a)) > math.sin(math.radians(2 * b)),
        "range_2_greater": lambda a, b: math.sin(math.radians(2 * b)) > math.sin(math.radians(2 * a)),
        "height_1_greater": lambda a, b: math.sin(math.radians(a)) ** 2 > math.sin(math.radians(b)) ** 2,
        "height_2_greater": lambda a, b: math.sin(math.radians(b)) ** 2 > math.sin(math.radians(a)) ** 2,
        "heights_equal": lambda a, b: math.isclose(math.sin(math.radians(a)) ** 2, math.sin(math.radians(b)) ** 2, abs_tol=1e-9),
        "time_1_greater": lambda a, b: math.sin(math.radians(a)) > math.sin(math.radians(b)),
        "time_2_greater": lambda a, b: math.sin(math.radians(b)) > math.sin(math.radians(a)),
        "apex_speed_1_greater": lambda a, b: math.cos(math.radians(a)) > math.cos(math.radians(b)),
        "apex_speed_2_greater": lambda a, b: math.cos(math.radians(b)) > math.cos(math.radians(a)),
    }
    return [{
        "id": f"og-mip-projectile-compare-{slug}", "family": "projectile_comparison",
        "context_cue": cue, "difficulty_estimate": "advanced" if slug in {"simulation-points", "garden-jets"} else "intermediate",
        "params": {"theta1": a, "theta2": b, "same_speed": True, "same_level": True},
        "claim_ids": claims, "truth": [bool(truth[c](a, b)) for c in claims],
    } for slug, cue, a, b, claims in rows]


def _ucm_cases() -> list[dict[str, Any]]:
    truth = {
        "speed_constant": True, "velocity_constant": False, "acceleration_inward": True,
        "acceleration_zero": False, "velocity_perpendicular_radius": True,
        "acceleration_parallel_velocity": False, "acceleration_direction_changes": True,
        "double_speed_quadruples_acceleration": True, "angular_speed_is_v_over_r": True,
        "larger_radius_increases_acceleration_at_fixed_speed": False,
    }
    rows = [
        ("rotating-sensor", "a sensor moving steadily around a circular calibration track", ["speed_constant", "velocity_constant", "acceleration_inward", "acceleration_zero"]),
        ("turntable-marker", "a marker fixed near the edge of a steadily rotating turntable", ["velocity_perpendicular_radius", "acceleration_parallel_velocity", "acceleration_direction_changes", "velocity_constant"]),
        ("model-car", "a model car maintaining constant speed around a circular test lane", ["speed_constant", "acceleration_inward", "larger_radius_increases_acceleration_at_fixed_speed", "acceleration_zero"]),
        ("centrifuge-sample", "a sample holder in a laboratory centrifuge after it reaches steady rotation", ["angular_speed_is_v_over_r", "velocity_perpendicular_radius", "acceleration_parallel_velocity", "acceleration_direction_changes"]),
        ("inspection-camera", "a camera moving at steady speed around a circular rail", ["double_speed_quadruples_acceleration", "speed_constant", "velocity_constant", "acceleration_inward"]),
    ]
    return [{
        "id": f"og-mip-ucm-{slug}", "family": "ucm_reasoning", "context_cue": cue,
        "difficulty_estimate": "foundational" if slug in {"rotating-sensor", "model-car"} else "intermediate",
        "claim_ids": claims, "truth": [truth[c] for c in claims], "params": {"uniform_circular_motion": True},
    } for slug, cue, claims in rows]


CATALOGUE = {
    "vector_projection": _vector_cases(),
    "resultant_components": _resultant_cases(),
    "average_velocity_2d": _average_velocity_cases(),
    "constant_acceleration_2d": _constant_acceleration_cases(),
    "projectile_comparison": _projectile_comparison_cases(),
    "ucm_reasoning": _ucm_cases(),
}


SYSTEM = r"""You are a Muse contributor drafting ORIGINAL Class 11 physics practice. You receive an abstract chapter profile and original, precomputed case specifications. No source question is present. Do not imitate a textbook, exam, website, distinctive scenario or familiar multi-part set.

Return only JSON: {"items":[...]} with exactly one wording item for every supplied case id, in the same order. Do not calculate or change values, ids, claim ids, truth values, units, option values or step targets.

For a numerical case return:
{"id":case_id,"title":short original title,"stem":question statement containing every supplied value exactly once with its unit,"ask":one clear request ending with the stated precision,"given_phrases":{given_id:the exact substring in stem that contains that given},"asked_phrase":exact short substring in ask naming what is requested,"steps":[{"target":target_id,"title":short title,"prompt":one physics idea only,"hints":[one or two progressively useful hints that do not reveal the numeric result],"formula_reasons":[three concise reasons aligned with the supplied formula choices],"mistake_reasons":{mistake_rule:concise tentative feedback}}],"independent_reasons":[four concise reasons aligned with supplied final options]}.

For a decision case return:
{"id":case_id,"title":short original title,"stem":original scenario including the supplied conditions,"ask":"Select all statements that must be true.","step":{"title":short title,"prompt":"Select all statements that must be true.","choices":[four concise statements aligned exactly with claim_ids],"reasons":[four concise explanations aligned with choices],"hints":[one or two non-answer-leaking hints],"worked":[one concise explanation for each true statement]}}.

Use plain English and LaTeX inside $...$. No HTML, URLs, citations, source references or claims of exam equivalence. Keep feedback short. A first hint may name the relation but cannot substitute values or reveal an answer. Formula reasons and mistake feedback explain the mistaken relation or calculation, not the student's intent. Ensure exact given phrases are literal substrings of the stem."""


def _formula_spec(family: str, target: str) -> dict[str, Any] | None:
    specs = {
        ("vector_projection", "component"): {
            "x": [r"V_x=V\cos\theta", r"V_x=V\sin\theta", r"V_x=V/\cos\theta"],
            "y": [r"V_y=V\sin\theta", r"V_y=V\cos\theta", r"V_y=V/\sin\theta"],
        },
        ("resultant_components", "R"): [r"R=\sqrt{R_x^2+R_y^2}", r"R=|R_x|+|R_y|", r"R=\sqrt{|R_x^2-R_y^2|}"],
        ("average_velocity_2d", "vavg"): [r"|\vec v_{av}|=\sqrt{\Delta x^2+\Delta y^2}/\Delta t", r"|\vec v_{av}|=(|\Delta x|+|\Delta y|)/\Delta t", r"|\vec v_{av}|=\sqrt{\Delta x^2+\Delta y^2}"],
        ("constant_acceleration_2d", "v"): [r"v=\sqrt{v_x^2+v_y^2}", r"v=|v_x|+|v_y|", r"v=\sqrt{u_x^2+u_y^2}"],
    }
    value = specs.get((family, target))
    return {"choices": value, "answer": 0} if isinstance(value, list) else value


def authoring_case(case: dict[str, Any]) -> dict[str, Any]:
    """Compact source-free case data sent to Muse."""
    family = case["family"]
    base = {k: case[k] for k in ("id", "family", "context_cue", "difficulty_estimate", "params") if k in case}
    if family == "vector_projection":
        p, d = case["params"], case["derived"]
        target = "component"
        formula_choices = _formula_spec(family, target)[p["axis"]]
        base.update({
            "kind": "numerical", "precision": "two decimal places",
            "givens": {"magnitude": [p["magnitude"], p["unit"]], "angle_deg": [p["angle_deg"], "degrees from +x"]},
            "steps": [{"target": target, "expected": rounded(d[target]), "unit": p["unit"], "formula_choices": formula_choices, "mistake_rules": [x["rule"] for x in case["options"][1:]]}],
            "final_options": case["options"],
        })
    elif family == "resultant_components":
        p, d = case["params"], case["derived"]
        base.update({"kind": "numerical", "precision": "two decimal places",
                     "givens": {k: [p[k], p["unit"]] for k in ("Ax", "Ay", "Bx", "By")},
                     "steps": [{"target": "Rx", "expected": d["Rx"], "unit": p["unit"], "mistake_rules": ["subtract_x"]},
                               {"target": "Ry", "expected": d["Ry"], "unit": p["unit"], "mistake_rules": ["subtract_y"]},
                               {"target": "R", "expected": rounded(d["R"]), "unit": p["unit"], "formula_choices": _formula_spec(family, "R")["choices"], "mistake_rules": [x["rule"] for x in case["options"][1:]]}],
                     "final_options": case["options"]})
    elif family == "average_velocity_2d":
        p, d = case["params"], case["derived"]
        base.update({"kind": "numerical", "precision": "two decimal places",
                     "givens": {"x0": [p["x0"], "m"], "y0": [p["y0"], "m"], "x1": [p["x1"], "m"], "y1": [p["y1"], "m"], "dt": [p["dt"], "s"]},
                     "steps": [{"target": "dx", "expected": d["dx"], "unit": "m", "mistake_rules": ["reverse_x_change"]},
                               {"target": "dy", "expected": d["dy"], "unit": "m", "mistake_rules": ["reverse_y_change"]},
                               {"target": "vavg", "expected": rounded(d["vavg"]), "unit": "m/s", "formula_choices": _formula_spec(family, "vavg")["choices"], "mistake_rules": [x["rule"] for x in case["options"][1:]]}],
                     "final_options": case["options"]})
    elif family == "constant_acceleration_2d":
        p, d = case["params"], case["derived"]
        base.update({"kind": "numerical", "precision": "two decimal places",
                     "givens": {"ux": [p["ux"], "m/s"], "uy": [p["uy"], "m/s"], "ax": [p["ax"], "m/s^2"], "ay": [p["ay"], "m/s^2"], "t": [p["t"], "s"]},
                     "steps": [{"target": "vx", "expected": d["vx"], "unit": "m/s", "mistake_rules": ["forget_time_x"]},
                               {"target": "vy", "expected": d["vy"], "unit": "m/s", "mistake_rules": ["forget_time_y"]},
                               {"target": "v", "expected": rounded(d["v"]), "unit": "m/s", "formula_choices": _formula_spec(family, "v")["choices"], "mistake_rules": [x["rule"] for x in case["options"][1:]]}],
                     "final_options": case["options"]})
    else:
        base.update({"kind": "decision", "claim_ids": case["claim_ids"], "truth": case["truth"]})
    return base


def _quantity(family: str, qid: str, unit: str) -> tuple[str, str]:
    labels = {
        "magnitude": ("V", "vector magnitude"), "angle_deg": (r"\theta", "direction angle"),
        "component": ("V_x" if family == "vector_projection" else "V", "requested signed component"),
        "Ax": ("A_x", "first x-component"), "Ay": ("A_y", "first y-component"),
        "Bx": ("B_x", "second x-component"), "By": ("B_y", "second y-component"),
        "Rx": ("R_x", "resultant x-component"), "Ry": ("R_y", "resultant y-component"), "R": ("R", "resultant magnitude"),
        "x0": ("x_0", "initial x-coordinate"), "y0": ("y_0", "initial y-coordinate"),
        "x1": ("x_1", "final x-coordinate"), "y1": ("y_1", "final y-coordinate"), "dt": (r"\Delta t", "elapsed time"),
        "dx": (r"\Delta x", "x-displacement"), "dy": (r"\Delta y", "y-displacement"), "vavg": (r"|\vec v_{av}|", "magnitude of average velocity"),
        "ux": ("u_x", "initial x-velocity"), "uy": ("u_y", "initial y-velocity"),
        "ax": ("a_x", "x-acceleration"), "ay": ("a_y", "y-acceleration"), "t": ("t", "elapsed time"),
        "vx": ("v_x", "final x-velocity"), "vy": ("v_y", "final y-velocity"), "v": ("v", "final speed"),
    }
    return labels[qid]


def _display(value: float, unit: str) -> str:
    suffix = "" if not unit else r"\,\mathrm{" + unit.replace("/", r"/") + "}"
    return f"${value:g}{suffix}$"


def _option_order(index: int) -> list[int]:
    order = list(range(4))
    random.Random(7100 + index).shuffle(order)
    return order


def _worked(family: str, target: str, case: dict[str, Any]) -> list[str]:
    p, d = case["params"], case.get("derived", {})
    if family == "vector_projection":
        trig = "cos" if p["axis"] == "x" else "sin"
        return [f"$V_{p['axis']}=V\\{trig}\\theta$", f"$V_{p['axis']}={p['magnitude']}\\{trig}({p['angle_deg']}^\\circ)$", f"$V_{p['axis']}={d['component']:.2f}\\,\\mathrm{{{p['unit']}}}$"]
    if family == "resultant_components":
        if target == "Rx": return ["$R_x=A_x+B_x$", f"$R_x={p['Ax']}+({p['Bx']})$", f"$R_x={d['Rx']}\\,\\mathrm{{N}}$"]
        if target == "Ry": return ["$R_y=A_y+B_y$", f"$R_y={p['Ay']}+({p['By']})$", f"$R_y={d['Ry']}\\,\\mathrm{{N}}$"]
        return ["$R=\\sqrt{R_x^2+R_y^2}$", f"$R=\\sqrt{{({d['Rx']})^2+({d['Ry']})^2}}$", f"$R={d['R']:.2f}\\,\\mathrm{{N}}$"]
    if family == "average_velocity_2d":
        if target == "dx": return ["$\\Delta x=x_1-x_0$", f"$\\Delta x={p['x1']}-({p['x0']})$", f"$\\Delta x={d['dx']}\\,\\mathrm{{m}}$"]
        if target == "dy": return ["$\\Delta y=y_1-y_0$", f"$\\Delta y={p['y1']}-({p['y0']})$", f"$\\Delta y={d['dy']}\\,\\mathrm{{m}}$"]
        return [r"$|\vec v_{av}|=\sqrt{\Delta x^2+\Delta y^2}/\Delta t$", f"$|\\vec v_{{av}}|=\\sqrt{{({d['dx']})^2+({d['dy']})^2}}/{p['dt']}$", f"$|\\vec v_{{av}}|={d['vavg']:.2f}\\,\\mathrm{{m/s}}$"]
    if target == "vx": return ["$v_x=u_x+a_xt$", f"$v_x={p['ux']}+({p['ax']})({p['t']})$", f"$v_x={d['vx']}\\,\\mathrm{{m/s}}$"]
    if target == "vy": return ["$v_y=u_y+a_yt$", f"$v_y={p['uy']}+({p['ay']})({p['t']})$", f"$v_y={d['vy']}\\,\\mathrm{{m/s}}$"]
    return ["$v=\\sqrt{v_x^2+v_y^2}$", f"$v=\\sqrt{{({d['vx']})^2+({d['vy']})^2}}$", f"$v={d['v']:.2f}\\,\\mathrm{{m/s}}$"]


def _step_mistakes(case: dict[str, Any], target: str, reasons: dict[str, str]) -> list[dict[str, Any]]:
    family, p, d = case["family"], case["params"], case.get("derived", {})
    values: dict[str, float] = {}
    if family == "vector_projection":
        values = {x["rule"]: x["value"] for x in case["options"][1:]}
    elif family == "resultant_components":
        if target == "Rx": values = {"subtract_x": p["Ax"] - p["Bx"]}
        elif target == "Ry": values = {"subtract_y": p["Ay"] - p["By"]}
        else: values = {x["rule"]: x["value"] for x in case["options"][1:]}
    elif family == "average_velocity_2d":
        if target == "dx": values = {"reverse_x_change": -d["dx"]}
        elif target == "dy": values = {"reverse_y_change": -d["dy"]}
        else: values = {x["rule"]: x["value"] for x in case["options"][1:]}
    elif family == "constant_acceleration_2d":
        if target == "vx": values = {"forget_time_x": p["ux"] + p["ax"]}
        elif target == "vy": values = {"forget_time_y": p["uy"] + p["ay"]}
        else: values = {x["rule"]: x["value"] for x in case["options"][1:]}
    return [{"id": rule, "value": rounded(value), "reason": reasons[rule], "working": rule.replace("_", " ")} for rule, value in values.items()]


def compile_plan(case: dict[str, Any], wording: dict[str, Any], index: int) -> dict[str, Any]:
    family = case["family"]
    if family in {"projectile_comparison", "ucm_reasoning"}:
        step = wording["step"]
        correct = [k for k, truth in enumerate(case["truth"]) if truth]
        plan = {
            "schema": "qx-guided-plan/v2", "id": case["id"] + "@1", "template_version": 1,
            "kind": "decision", "title": wording["title"], "seed": 4100 + index,
            "chapter_title": "Motion In A Plane", "problem": wording["stem"] + " " + wording["ask"],
            "question": {"stem": wording["stem"], "ask": wording["ask"], "highlights": [], "precision_note": ""},
            "givens": [], "asked": [], "steps": [{
                "id": family, "title": step["title"], "type": "decision", "prompt": step["prompt"],
                "multi": True, "choices": step["choices"], "correct_indices": correct,
                "reasons": step["reasons"], "hints": step["hints"], "worked": step["worked"], "figures": [],
            }],
            "answer": " · ".join(step["choices"][k] for k in correct),
        }
        return plan

    sent = authoring_case(case)
    givens = []
    for qid, pair in sent["givens"].items():
        value, unit = pair
        label, name = _quantity(family, qid, unit)
        phrase = wording["given_phrases"][qid]
        givens.append({"id": qid, "label": label, "name": name, "unit": unit, "value": value,
                       "card": f"{value:g} {unit}", "phrase": phrase, "display": _display(value, unit)})
    steps = []
    wording_steps = {x["target"]: x for x in wording["steps"]}
    for step_index, spec in enumerate(sent["steps"]):
        target, unit, expected = spec["target"], spec["unit"], float(spec["expected"])
        label, _ = _quantity(family, target, unit)
        if family == "vector_projection" and target == "component":
            label = "V_" + case["params"]["axis"]
        ws = wording_steps[target]
        formula_spec = _formula_spec(family, target)
        if family == "vector_projection" and formula_spec:
            formula_spec = {"choices": formula_spec[case["params"]["axis"]], "answer": 0}
        formula = None
        if formula_spec:
            formula_order = list(range(3))
            random.Random(5100 + index * 10 + step_index).shuffle(formula_order)
            formula = {"choices": ["$" + formula_spec["choices"][k] + "$" for k in formula_order],
                       "answer": formula_order.index(0), "reasons": [ws["formula_reasons"][k] for k in formula_order]}
        steps.append({
            "id": target, "title": ws["title"], "type": "numeric", "prompt": ws["prompt"],
            "target": target, "label": label, "unit": unit, "expected": expected,
            "grading": {"dp": 2, "practice_percent": 5 if target == sent["steps"][-1]["target"] else 0},
            "formula": formula, "hints": ws["hints"], "worked": _worked(family, target, case),
            "figures": ([{"tool": "vectors", "params": {"vectors": [{"label": "V", "magnitude": case["params"]["magnitude"], "angle": case["params"]["angle_deg"], "color": "v"}], "show_angles": True, "show_components": False, "show_resultant": False, "unit": case["params"]["unit"]}}] if family == "vector_projection" else []),
            "mistakes": _step_mistakes(case, target, ws["mistake_reasons"]),
        })
    final = steps[-1]
    _, final_name = _quantity(family, final["target"], final["unit"])
    asked = [{"id": final["target"], "label": final["label"], "name": final_name, "unit": final["unit"],
              "expected": final["expected"], "grading": final["grading"]}]
    option_order = _option_order(index)
    option_values = [case["options"][k]["value"] for k in option_order]
    plan = {
        "schema": "qx-guided-plan/v2", "id": case["id"] + "@1", "template_version": 1,
        "kind": "numerical", "title": wording["title"], "seed": 3100 + index,
        "chapter_title": "Motion In A Plane", "problem": wording["stem"] + " " + wording["ask"],
        "question": {"stem": wording["stem"], "ask": wording["ask"], "precision_note": "Give the final answer to two decimal places.",
                     "highlights": [{"id": g["id"], "phrase": g["phrase"]} for g in givens], "asked_phrase": wording["asked_phrase"]},
        "givens": givens, "asked": asked, "steps": steps,
        "answer": f"${final['label']}={final['expected']:.2f}\\,\\mathrm{{{final['unit']}}}$",
        "independent": {"choices": [f"${v:.2f}\\,\\mathrm{{{final['unit']}}}$" for v in option_values],
                        "correct_indices": [option_order.index(0)],
                        "reasons": [wording["independent_reasons"][k] for k in option_order]},
    }
    return plan


def validate_wording(case: dict[str, Any], wording: dict[str, Any]) -> None:
    if wording.get("id") != case["id"]:
        raise ValueError("wording id mismatch")
    if any(token in json.dumps(wording).lower() for token in ("ncert", "exemplar", "source question", "copyright-free")):
        raise ValueError("wording contains a forbidden source claim")
    if case["family"] not in {"projectile_comparison", "ucm_reasoning"}:
        sent = authoring_case(case)
        if set(wording.get("given_phrases", {})) != set(sent["givens"]):
            raise ValueError("given phrase ids mismatch")
        if any(phrase not in wording.get("stem", "") for phrase in wording["given_phrases"].values()):
            raise ValueError("given phrase is not an exact stem substring")
        targets = [x["target"] for x in wording.get("steps", [])]
        if targets != [x["target"] for x in sent["steps"]]:
            raise ValueError("wording step targets mismatch")
        for spec, ws in zip(sent["steps"], wording["steps"]):
            if not ws.get("hints") or set(ws.get("mistake_reasons", {})) != set(spec["mistake_rules"]):
                raise ValueError("missing hints or mistake reasons")
            needed = 3 if spec.get("formula_choices") else 0
            if needed and len(ws.get("formula_reasons", [])) != needed:
                raise ValueError("formula reasons mismatch")
        if len(wording.get("independent_reasons", [])) != 4:
            raise ValueError("independent reasons mismatch")
    else:
        step = wording.get("step", {})
        if len(step.get("choices", [])) != 4 or len(step.get("reasons", [])) != 4 or not step.get("hints") or not step.get("worked"):
            raise ValueError("decision wording incomplete")


def validate_app_plan(plan: dict[str, Any]) -> None:
    """Reuse the conversion validator, with its phase-specific figure ban isolated.

    This experiment permits only the already-supported vectors tool and validates
    its closed parameter shape here; browser figure validation runs separately.
    """
    from backend.services.exemplar_interactive import validate_plan
    structural = copy.deepcopy(plan)
    for step in structural.get("steps", []):
        step["figures"] = []
    validate_plan(structural)
    for step in plan.get("steps", []):
        for figure in step.get("figures", []):
            if figure.get("tool") != "vectors":
                raise ValueError("unsupported figure tool")
            params = figure.get("params", {})
            vectors = params.get("vectors")
            if (not isinstance(vectors, list) or len(vectors) != 1 or
                    set(vectors[0]) != {"label", "magnitude", "angle", "color"} or
                    not all(isinstance(vectors[0].get(k), (int, float)) for k in ("magnitude", "angle")) or
                    set(params) != {"vectors", "show_angles", "show_components", "show_resultant", "unit"}):
                raise ValueError("invalid vectors figure parameters")


def generation_request(profile: dict[str, Any], cases: list[dict[str, Any]]) -> dict[str, Any]:
    payload = {"profile": profile, "cases": [authoring_case(c) for c in cases]}
    serialized = json.dumps(payload, ensure_ascii=False).lower()
    if "source_question" in serialized or "closest_source" in serialized:
        raise ValueError("generation payload contains an individual source field")
    return payload


def parse_reply(text: str) -> tuple[dict[str, Any], int]:
    body = text.strip()
    if body.startswith("```"):
        body = "\n".join(body.splitlines()[1:-1])
    repairs = 0
    while True:
        try:
            return json.loads(body), repairs
        except json.JSONDecodeError as error:
            # Bounded local repair for Muse's observed duplicated closing brace.
            if repairs >= 8 or error.pos < 1 or body[error.pos - 1] != "}":
                raise
            body = body[:error.pos - 1] + body[error.pos:]
            repairs += 1


class Muse:
    def __init__(self, output: Path, cap: float, resume: bool = False):
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
        self.key = os.environ.get("META_API_KEY", "").strip("\"' ")
        if not self.key:
            raise RuntimeError("Configured META_API_KEY is unavailable")
        self.output, self.cap = output, cap
        usage_path = output / "usage.json"
        self.calls = json.loads(usage_path.read_text()).get("calls", []) if resume and usage_path.exists() else []

    @property
    def spent(self) -> float:
        return sum(x["cost_usd"] for x in self.calls if x.get("cost_usd") is not None)

    def call(self, name: str, request: dict[str, Any]) -> dict[str, Any]:
        request_text = json.dumps(request, ensure_ascii=False, separators=(",", ":"))
        conservative_input = math.ceil((len(SYSTEM) + len(request_text)) / 3)
        conservative_cost = conservative_input * PRICE_IN / 1_000_000 + MAX_OUTPUT_TOKENS * PRICE_OUT / 1_000_000
        if self.spent + conservative_cost > self.cap:
            raise ValueError("Pilot spending cap would be exceeded before the next call")
        call_no = len(self.calls) + 1
        call_dir = self.output / "calls" / f"{call_no:02d}-{name}"
        call_dir.mkdir(parents=True, exist_ok=False)
        write_json(call_dir / "request.json", request)
        row = {"batch": name, "model": MODEL, "status": "started", "input_tokens": None,
               "output_tokens": None, "cost_usd": None, "seconds": None, "repairs": 0}
        self.calls.append(row)
        started = time.monotonic()
        try:
            body = json.dumps({"model": MODEL,
                               "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": request_text}],
                               "temperature": 0.35, "max_tokens": MAX_OUTPUT_TOKENS}).encode()
            http_request = urllib.request.Request("https://api.meta.ai/v1/chat/completions", body,
                                                  {"Content-Type": "application/json", "Authorization": "Bearer " + self.key})
            with urllib.request.urlopen(http_request, timeout=180) as response_stream:
                response = json.load(response_stream)
            usage = response.get("usage") or {}
            pin, pout = usage.get("prompt_tokens"), usage.get("completion_tokens")
            row.update(input_tokens=pin, output_tokens=pout,
                       cost_usd=None if pin is None or pout is None else (pin * PRICE_IN + pout * PRICE_OUT) / 1_000_000,
                       finish_reason=response["choices"][0].get("finish_reason"))
            raw = response["choices"][0]["message"].get("content") or ""
            (call_dir / "response.txt").write_text(raw)
            parsed, repairs = parse_reply(raw)
            row["repairs"] = repairs
            write_json(call_dir / "parsed.json", parsed)
            row["status"] = "received"
            return parsed
        except Exception as error:
            row.update(status="failed", error_type=type(error).__name__)
            raise
        finally:
            row["seconds"] = round(time.monotonic() - started, 3)
            write_json(self.output / "usage.json", {
                "model": MODEL, "pilot_cap_usd": self.cap,
                "rates_per_million": {"input": PRICE_IN, "output": PRICE_OUT},
                "calls": self.calls, "total_cost_usd": None if any(x.get("cost_usd") is None for x in self.calls) else self.spent,
                "total_seconds": round(sum(x.get("seconds") or 0 for x in self.calls), 3),
            })


def run(output: Path, cap: float, resume: bool = False) -> dict[str, Any]:
    output = private_output(output)
    if any(output.iterdir()) and not resume:
        raise ValueError("Choose a new empty private output directory")
    profile = json.loads(PROFILE.read_text())
    muse = Muse(output, cap, resume=resume)
    accepted, rejected = [], []
    batches = [("schema-trial", CATALOGUE["vector_projection"][:3]),
               ("vector-projection-rest", CATALOGUE["vector_projection"][3:])]
    batches += [(name, CATALOGUE[name]) for name in ("resultant_components", "average_velocity_2d", "constant_acceleration_2d", "projectile_comparison", "ucm_reasoning")]
    for batch_no, (name, cases) in enumerate(batches):
        request = generation_request(profile, cases)
        parsed_path = output / "calls" / f"{batch_no + 1:02d}-{name}" / "parsed.json"
        parsed = json.loads(parsed_path.read_text()) if resume and parsed_path.exists() else muse.call(name, request)
        wordings = parsed.get("items", []) if isinstance(parsed, dict) else []
        by_id = {x.get("id"): x for x in wordings if isinstance(x, dict)}
        batch_accept = 0
        for case in cases:
            try:
                wording = by_id[case["id"]]
                validate_wording(case, wording)
                plan = compile_plan(case, wording, len(accepted) + len(rejected))
                validate_app_plan(plan)
                item_index = len(accepted) + len(rejected)
                accepted.append({"id": case["id"], "status": "in_review", "plan": plan,
                                 "analysis": {"family": case["family"], "difficulty_estimate": case["difficulty_estimate"],
                                              "params": case.get("params", {}), "derived": case.get("derived"),
                                              "option_rules": ([case["options"][k] for k in _option_order(item_index)] if case.get("options") else None),
                                              "claim_ids": case.get("claim_ids"),
                                              "truth": case.get("truth"), "generation_batch": name}})
                batch_accept += 1
            except Exception as error:
                rejected.append({"id": case["id"], "status": "rejected", "batch": name,
                                 "reason": f"{type(error).__name__}: {str(error)[:500]}"})
        if batch_no == 0 and batch_accept != len(cases):
            write_json(output / "accepted.json", {"schema": "qx-original-guided-bank/v1", "status": "in_review",
                                                   "chapter_id": profile["chapter"]["id"], "items": accepted})
            write_json(output / "rejected.json", {"items": rejected})
            break
        write_json(output / "accepted.json", {"schema": "qx-original-guided-bank/v1", "status": "in_review",
                                               "chapter_id": profile["chapter"]["id"], "items": accepted})
        write_json(output / "rejected.json", {"items": rejected})
    summary = {"requested": 30, "accepted": len(accepted), "rejected": len(rejected),
               "repairs": sum(x["repairs"] for x in muse.calls), "calls": len(muse.calls),
               "input_tokens": sum(x.get("input_tokens") or 0 for x in muse.calls) if all(x.get("input_tokens") is not None for x in muse.calls) else None,
               "output_tokens": sum(x.get("output_tokens") or 0 for x in muse.calls) if all(x.get("output_tokens") is not None for x in muse.calls) else None,
               "cost_usd": None if any(x.get("cost_usd") is None for x in muse.calls) else muse.spent,
               "elapsed_seconds": round(sum(x.get("seconds") or 0 for x in muse.calls), 3),
               "database_writes": 0, "status": "in_review", "completed_at": datetime.now(timezone.utc).isoformat()}
    write_json(output / "summary.json", summary)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pilot-cap-usd", type=float, default=DEFAULT_CAP)
    parser.add_argument("--run-paid-muse", action="store_true")
    parser.add_argument("--resume", action="store_true", help="reuse saved successful calls in this private output directory")
    args = parser.parse_args()
    if not args.run_paid_muse:
        parser.error("Paid generation is opt-in; add --run-paid-muse")
    if not 0 < args.pilot_cap_usd <= DEFAULT_CAP:
        parser.error(f"pilot cap must be in (0, {DEFAULT_CAP}]")
    print(json.dumps(run(args.output, args.pilot_cap_usd, resume=args.resume), ensure_ascii=False))


if __name__ == "__main__":
    main()
