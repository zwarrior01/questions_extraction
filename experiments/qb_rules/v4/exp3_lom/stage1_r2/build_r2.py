"""Build the revised Stage 1 deliverables (r2) from the ORIGINAL construct data plus corrections.py, operators.py
(via evidence/outputs/operators_report.json) and capabilities.py.

    python test_operators.py && python build_r2.py

Writes:
  construct_map_r2.json / .md   the revised construct map (intent, may state, must withhold, validity, typed
                                misconceptions with operator status and a worked example)
  CHANGES.md                    every change against stage1/construct_map.json, with its reason and source
  coverage_map_r2.json / .md    skill -> capabilities -> status per dimension -> planned stage, with totals
The original files in ../stage1/ are not modified.
"""
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
STAGE1 = HERE.parent / "stage1"
sys.path.insert(0, str(HERE))
from corrections import R  # noqa: E402
from capabilities import CAPS, SKILL_PLAN, ENGINE_STATUS  # noqa: E402

TYPE = {"b": "belief", "p": "procedure", "s": "slip"}
FORM = {"v": "value", "c": "choice", "t": "statement", "d": "diagram"}


def load_original():
    spec = importlib.util.spec_from_file_location("construct_data_v1", STAGE1 / "construct_data.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.S


def operator_index():
    rep = json.loads((HERE / "evidence/outputs/operators_report.json").read_text())
    if rep["failures"]:
        sys.exit("operators_report has failures; run test_operators.py first")
    idx = {}
    for c in rep["cases"]:
        for oid, v in c["ops"].items():
            base = oid.rstrip("b")
            idx.setdefault((c["skill"], base), []).append({"case": c["case"], "op": oid, "desc": c["desc"], "unit": c["unit"], "key": c["key_worked"],
                                                           "wrong": v["worked"], "wrong_unit": v.get("unit", c["unit"]), "key_collision_rate": v["key_collision_rate"], "declared_weak": v["declared_weak"]})
    return idx


def fmt(x):
    return f"{x:.3g}" if abs(x) >= 1e-3 or x == 0 else f"{x:.2e}"


def build_skill(s, ops):
    sid = s["id"]
    r = R[sid]
    out = {k: s[k] for k in ("id", "area", "statement", "tested_knowledge", "may_state", "prerequisites", "representations", "levels", "difficulty_drivers", "exam_relevance", "source")}
    changes = []
    for field, text, source, why in r["fix"]:
        changes.append({"skill": sid, "field": field, "source": source, "why": why, "before": s[field], "after": text})
        out[field] = text
    mis = [dict(m) for m in s["misconceptions"]]
    for i, (belief, op) in r["mis_fix"].items():
        changes.append({"skill": sid, "field": f"misconception {sid}.{i}", "source": "astra" if sid in ("LOM-23", "LOM-36") else "r2",
                        "why": "made precise (definable wrong answer) or corrected", "before": mis[i]["belief"] + " || " + mis[i]["error_operator"], "after": belief + " || " + op})
        mis[i] = {"belief": belief, "error_operator": op}
    for belief, op in r["mis_add"]:
        changes.append({"skill": sid, "field": f"misconception {sid}.{len(mis)} (added)", "source": "astra" if sid == "LOM-18" else "r2",
                        "why": "missing misconception", "before": "", "after": belief + " || " + op})
        mis.append({"belief": belief, "error_operator": op})
    if len(r["mis_types"]) != len(mis) or len(r["mis_forms"]) != len(mis):
        sys.exit(f"{sid}: {len(mis)} misconceptions but types {r['mis_types']} forms {r['mis_forms']}")
    merged = {i: note for idxs, note in r["mis_merge"] for i in idxs}
    for idxs, note in r["mis_merge"]:
        changes.append({"skill": sid, "field": "misconceptions " + ", ".join(f"{sid}.{i}" for i in idxs) + " merged", "source": "r2",
                        "why": note, "before": "listed as separate computable misconceptions", "after": "one distractor; the separate beliefs kept as teaching notes"})
    recs = []
    for i, m in enumerate(mis):
        form = FORM[r["mis_forms"][i]]
        exe = ops.get((sid, f"{sid[4:]}.{i}"), [])
        if form == "value" and exe:
            weak = [e for e in exe if e["declared_weak"]]
            status = "not usable as a distractor (see note)" if weak and len(weak) == len(exe) else "executable; checked on a hand-worked case and over random valid situations"
        elif form == "value":
            status = "merged (same answer as another mistake)" if i in merged and merged[i] else "specified in words only"
        elif form == "choice":
            status = "specified: the wrong option is named; needs an option set in Stage 2"
        elif form == "statement":
            status = "needs the statement bank (K7, not built)"
        else:
            status = "needs the free-body-diagram capability (K8, not built)"
        notes = []
        for e in exe:
            if e["declared_weak"]:
                notes.append(e["declared_weak"])
            elif (e["key_collision_rate"] or 0) >= 0.10:
                notes.append(f"close to the correct answer in {round(100 * e['key_collision_rate'])}% of valid situations ({e['desc']}); the generator must avoid those situations")
        if i in merged:
            notes.append(merged[i])
        example = " || ".join(f"{e['desc']}: correct {fmt(e['key'])} {e['unit']}, this mistake gives {fmt(e['wrong'])} {e['wrong_unit']}" for e in exe)
        examples = [{"situation": e["desc"], "correct": fmt(e["key"]), "wrong": fmt(e["wrong"]), "unit": e["unit"], "wrong_unit": e["wrong_unit"]} for e in exe]
        recs.append({"id": f"{sid}.{i}", "belief": m["belief"], "wrong_answer_spec": m["error_operator"], "type": TYPE[r["mis_types"][i]], "form": form,
                     "status": status, "operators": [f"{e['case']}:{e['op']}" for e in exe], "worked_example": example, "worked_examples": examples, "notes": notes})
    out.update({"intent": r["intent"], "must_withhold": out.pop("tested_knowledge"), "may_state": [x for x in out["may_state"] if not x.startswith("NOTE:")],
                "validity": r["validity"], "misconceptions": recs})
    out["level_note"] = next((x[6:] for x in s["may_state"] if x.startswith("NOTE:")), "")
    return out, changes


def main():
    original = load_original()
    ops = operator_index()
    stage1_cov = {c["id"]: c for c in json.loads((STAGE1 / "coverage.json").read_text())["skills"]}
    skills, changes = [], []
    for s in original:
        sk, ch = build_skill(s, ops)
        skills.append(sk)
        changes += ch
    (HERE / "construct_map_r2.json").write_text(json.dumps({"chapter": "Laws of Motion (Class 11 Physics)", "revision": "r2 (2026-10-14)", "skills": skills}, indent=1, ensure_ascii=False))

    # --- misconception accounting
    allm = [m for s in skills for m in s["misconceptions"]]
    acct = {"total": len(allm), "by_type": Counter(m["type"] for m in allm), "by_form": Counter(m["form"] for m in allm),
            "by_status": Counter(m["status"] for m in allm)}

    # --- coverage map
    cov = []
    for s in skills:
        caps, stage, reason = SKILL_PLAN[s["id"]]
        forms = Counter(m["form"] for m in s["misconceptions"])
        eng = stage1_cov[s["id"]]["engine"]["score"]
        row = {"id": s["id"], "statement": s["statement"], "stage": stage, "reason": reason, "capabilities": caps,
               "calculation": "n/a (conceptual)" if all(m["form"] in ("statement", "diagram") for m in s["misconceptions"]) else ENGINE_STATUS[eng],
               "parameter_construction": "NEW (validity conditions written; no sampler built)",
               "distractors": {"value": forms.get("value", 0), "choice": forms.get("choice", 0), "statement": forms.get("statement", 0), "diagram": forms.get("diagram", 0),
                               "value_executable": sum(1 for m in s["misconceptions"] if m["status"].startswith("executable"))},
               "assessment_pattern": [f"{c} ({CAPS[c]['status']})" for c in caps],
               "verification": "NEW: independent reference solver per capability (pattern IQ: experiments/qb/reference.py); blind solve IQ for L2-L3 only (Exp 2)"
               if any(m["form"] == "value" for m in s["misconceptions"]) else "NEW: statement-bank review / diagram validity checker"}
        cov.append(row)
    totals = {"by_stage": Counter(r["stage"] for r in cov), "calculation": Counter(r["calculation"] for r in cov)}
    (HERE / "coverage_map_r2.json").write_text(json.dumps({"status_vocabulary": "IQ implemented and used for questions; IN implemented, never used for questions; EX extension; NEW; DEF deferred",
                                                           "capabilities": CAPS, "skills": cov, "totals": {k: dict(v) for k, v in totals.items()},
                                                           "misconceptions": {k: (dict(v) if isinstance(v, Counter) else v) for k, v in acct.items()}}, indent=1, ensure_ascii=False))

    # --- markdown
    md = ["# Laws of Motion construct map, revision r2 (2026-10-14)", "",
          "Built by `build_r2.py` from the original `../stage1/construct_data.py` plus `corrections.py` and the executable operators in",
          "`operators.py`. Every change is listed with its reason in `CHANGES.md`. The original files are unchanged.", "",
          f"Misconceptions: {acct['total']} total. By type: " + ", ".join(f"{k} {v}" for k, v in acct["by_type"].items()) +
          ". By form: " + ", ".join(f"{k} {v}" for k, v in acct["by_form"].items()) + ".", "",
          "By status:", *[f"- {k}: {v}" for k, v in acct["by_status"].most_common()], ""]
    for s in skills:
        md += [f"## {s['id']} {s['area']}", "", f"**Skill.** {s['statement']}", "", f"**Intent.** {s['intent']}", "",
               f"**Must withhold (tested knowledge).** {s['must_withhold']}", "", "**May state.** " + "; ".join(s["may_state"]), ""]
        if s["level_note"]:
            md += [f"**Level note.** {s['level_note']}", ""]
        md += ["**Physical validity conditions.**", *[f"- {v}" for v in s["validity"]], "", "| # | Mistake | Type | Form | Status | Worked example | Notes |", "|---|---|---|---|---|---|---|"]
        for m in s["misconceptions"]:
            md.append(f"| {m['id']} | {m['belief']} | {m['type']} | {m['form']} | {m['status']} | {m['worked_example']} | {' '.join(m['notes'])} |")
        md += ["", "**Levels.** " + "; ".join(s["levels"]), "", "**Exam relevance.** " + "; ".join(s["exam_relevance"]), ""]
    (HERE / "construct_map_r2.md").write_text("\n".join(md))

    ch = ["# Changes in construct map r2 against stage1/construct_map.json", "",
          "Source: `astra` = flagged by Astra's review (as relayed by the owner); `r2` = found in this revision's full review of all 38 cards.", "",
          f"{len(changes)} changes in {len({c['skill'] for c in changes})} skills. New fields on every skill: intent, physical validity conditions, a type (belief / procedure / slip) and a form (value / choice / statement / diagram) for every misconception, and its operator status.", ""]
    for c in changes:
        ch += [f"## {c['skill']}: {c['field']} ({c['source']})", "", f"**Why.** {c['why']}", "", f"**Before.** {c['before']}", "", f"**After.** {c['after']}", ""]
    (HERE / "CHANGES.md").write_text("\n".join(ch))

    cm = ["# Skill-to-capability coverage map, revision r2", "",
          "Status words: **IQ** implemented and already used to produce evaluated questions; **IN** implemented (checked by a probe) but never used",
          "by a question generator; **EX** small extension; **NEW** new work; **DEF** deferred. A capability is counted as reusable only after the",
          "Stage 2 transfer test (`STAGE2_PLAN.md`).", "", "## Capabilities", "", "| Id | Capability | Status | Evidence | Second-chapter transfer test |", "|---|---|---|---|---|"]
    for k, c in CAPS.items():
        cm.append(f"| {k} | {c['name']} | {c['status']} | {c['evidence']} | {c['transfer_test']} |")
    cm += ["", "## Totals", "", "Planned stage: " + ", ".join(f"{k} {v}" for k, v in totals["by_stage"].items()) + ".",
           "Calculation support (Stage 1 agent's probe-verified scores, re-labelled): " + ", ".join(f"{k} {v}" for k, v in totals["calculation"].items()) + ".",
           "No LoM question has been produced by any capability yet, so no LoM skill is IQ in any dimension.", "",
           "## Skills", "", "| Skill | Stage | Capabilities | Calculation | Distractors (value/choice/statement/diagram; executable) | Verification | Reason |", "|---|---|---|---|---|---|---|"]
    for r in cov:
        d = r["distractors"]
        cm.append(f"| {r['id']} | {r['stage']} | {', '.join(r['assessment_pattern'])} | {r['calculation']} | {d['value']}/{d['choice']}/{d['statement']}/{d['diagram']}; {d['value_executable']} | {r['verification']} | {r['reason']} |")
    (HERE / "coverage_map_r2.md").write_text("\n".join(cm))
    print(json.dumps({"skills": len(skills), "changes": len(changes), "misconceptions": {k: (dict(v) if isinstance(v, Counter) else v) for k, v in acct.items()},
                      "stages": dict(totals["by_stage"]), "calculation": dict(totals["calculation"])}, indent=1))


if __name__ == "__main__":
    main()
