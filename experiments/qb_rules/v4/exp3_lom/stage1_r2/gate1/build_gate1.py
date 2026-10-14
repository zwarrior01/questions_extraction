"""Gate 1 review sheets for the owner (r2): educational decisions only, no engineering internals.

    python build_gate1.py -> gate1_cards.html (38 skills) and gate1_decisions.html (8 decisions), plus their item JSON

Cards show, in plain words: what the student should be able to do; what a question on it checks; what a question may
tell the student; what it must NOT tell (the tested knowledge); when the situation is physically valid; the mistakes
wrong options will come from, with a worked wrong answer where one is computed; levels and exams; what changed since
the first version and why; and when it is planned. Operator ids, code status and file names are not shown.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
R2 = HERE.parent
sys.path.insert(0, str(R2.parents[1] / "sheets"))
import build_sheet  # noqa: E402

KIND = {"belief": "wrong idea", "procedure": "method error", "slip": "slip (arithmetic or units)"}
FORM = {"value": "wrong number", "choice": "wrong option", "statement": "false statement", "diagram": "wrong diagram"}
CODES = [["PHYS", "a physics statement on this card is wrong or needs a condition"], ["WITHHOLD", "'must not tell' is wrong, vague or incomplete"],
         ["ALLOW", "something the question may tell the student should not be allowed, or something needed is missing"],
         ["VALID", "a physical-validity condition is wrong or missing"], ["MISTAKE", "a listed mistake is not one real students make, or its wrong answer is wrong"],
         ["MISSING", "an important student mistake is missing"], ["SCOPE", "outside the syllabus or exam level"], ["SPLIT", "should be split"],
         ["MERGE", "duplicates another skill"], ["LEVEL", "levels are wrong"]]


PLAIN = {"K1": "numeric questions", "K2": "force and vector calculations", "K3": "friction decisions", "K4": "connected bodies",
         "K5": "momentum bookkeeping", "K6": "circular motion and accelerating frames", "K7": "checked true/false statements",
         "K8": "free-body diagrams", "K9": "graphs", "K10": "comparison questions", "K11": "which-case-applies questions"}


def plain_plan(plan):
    import re
    reason = re.sub(r"\s*\(?via K\d+\)?|\bK\d+\b", "", plan["reason"]).strip(" ;,")
    return f"{plan['stage']}: {reason}. Question types: " + ", ".join(PLAIN[c] for c in plan["capabilities"]) + "."


def main():
    cm = json.loads((R2 / "construct_map_r2.json").read_text())
    cov = {c["id"]: c for c in json.loads((R2 / "coverage_map_r2.json").read_text())["skills"]}
    changes = {}
    for line in (R2 / "CHANGES.md").read_text().split("\n## ")[1:]:
        head, body = line.split("\n", 1)
        sid = head.split(":")[0]
        why = body.split("**Why.** ", 1)[1].split("\n", 1)[0]
        changes.setdefault(sid, []).append(why)
    cards = []
    for n, s in enumerate(cm["skills"], 1):
        mistakes = []
        for m in s["misconceptions"]:
            t = f"{m['belief']} [{KIND[m['type']]}; {FORM[m['form']]}]"
            if m["worked_examples"]:
                e = m["worked_examples"][0]
                u = lambda x: "" if x == "1" else " " + x.replace("deg", "degrees")
                t += f". Example ({e['situation']}): correct {e['correct']}{u(e['unit'])}; this mistake gives {e['wrong']}{u(e['wrong_unit'])}"
            if "merged" in m["status"]:
                t += " (gives the same answer as another mistake on this card, so one question cannot tell them apart)"
            if "not usable" in m["status"]:
                t += " (too close to the correct answer to be a useful wrong option)"
            mistakes.append(t)
        plan = cov[s["id"]]
        fields = [["Student should be able to", s["statement"]], ["A question on this checks", s["intent"]],
                  ["The question MAY tell the student", s["may_state"]], ["The question must NOT tell the student (this is what is tested)", s["must_withhold"]],
                  ["Physically valid only if", s["validity"]], ["Wrong options will come from these mistakes", mistakes],
                  ["Levels", s["levels"]], ["Exams", s["exam_relevance"]], ["Planned", plain_plan(plan)]]
        if s["level_note"]:
            fields.insert(4, ["Level note", s["level_note"]])
        if s["id"] in changes:
            fields.insert(0, ["Changed since the first version", changes[s["id"]]])
        cards.append({"id": s["id"], "n": n, "kind": "card", "fields": fields})
    (HERE / "cards.json").write_text(json.dumps(cards, indent=1, ensure_ascii=False))
    build_sheet.build(cards, HERE / "gate1_cards.html", "exp3_gate1_r2", f"Gate 1 (revised): Laws of Motion, {len(cards)} skills",
        "<p><b>What you are deciding.</b> Each card is the basis for every question the system will generate for one skill. You are checking the "
        "physics and the teaching intent, not code. Cards that changed since the first version say what changed and why at the top.</p>"
        "<p><b>Per card:</b> approve / approve with edits / revise / drop; tick what is wrong; write the change in the note. The most important lines are "
        "<i>must NOT tell</i> (if a question states it, the question no longer tests the skill) and <i>mistakes</i> (they become the wrong options). "
        "About 2 minutes a card; the timer counts only active time and progress is saved in this browser.</p>"
        "<p><b>When done:</b> press <i>Download results</i> and save the file as <code>experiments/qb_rules/v4/exp3_lom/stage1_r2/gate1/exp3_gate1_r2.results.json</code>. "
        "Then open <code>gate1_decisions.html</code> (8 short decisions).</p>",
        codes=CODES, verdicts=["approve", "approve with edits", "revise", "drop"])

    D = [("D1 Variable mass (LOM-08)", "Keep, tagged JEE Advanced only (bullets per second, water jets, conveyor belts, rocket thrust).", "Not in NEET or CBSE wording; in the JEE Advanced syllabus. Dropping it removes one numeric skill."),
         ("D2 Pseudo-forces (LOM-32)", "Keep, tagged JEE Advanced only.", "JEE Advanced lists 'inertial and uniformly accelerated frames'; NEET and CBSE do not."),
         ("D3 Conical pendulum (LOM-37)", "Keep, tagged JEE Main and Advanced.", "Not named in any syllabus line but standard in JEE preparation; uses only Laws of Motion ideas."),
         ("D4 Vertical circle (LOM-38)", "Keep the hump and dip here; move string tension in a vertical circle (which needs energy conservation) to Work, Energy and Power.", "NEET lists the vertical circle under Work, Energy and Power."),
         ("D5 Deferred skills", "Defer LOM-27 (movable pulleys and constraints), LOM-28 (rope with mass) and LOM-30 (accelerations just after a cut) until after Stage 3.", "JEE Advanced items needing new constraint machinery; low NEET value."),
         ("D6 Stage 2 scope", "Build five capabilities (vector and force balance, friction decisions, statement bank, free-body diagrams, graphs) for 18 skills, and test each on another chapter without changing its code.", "Chosen to measure real question-design reuse and to include conceptual and visual questions, not to maximise coverage. The other skills are assigned to Stage 3 or deferred."),
         ("D7 Where new physics lives", "New engines in experimental Python only; no edits to the production JavaScript formula library. Production fixes for the five reproduced failures are listed separately for your later approval.", "The JS library cannot be extended without editing production files."),
         ("D8 Review budget for Stage 2", "Up to about 4 hours of your review in Stage 2 (statement bank about 1 hour; blind samples about 2 hours); stop and rethink above 6 hours.", "Every sheet times active review, so the real figure will be measured.")]
    dec = [{"id": d[0].split()[0], "n": i, "kind": "card", "fields": [["Decision", d[0]], ["Proposal", d[1]], ["Why", d[2]]]} for i, d in enumerate(D, 1)]
    (HERE / "decisions.json").write_text(json.dumps(dec, indent=1, ensure_ascii=False))
    build_sheet.build(dec, HERE / "gate1_decisions.html", "exp3_gate1_decisions", "Gate 1 decisions (8)",
        "<p>Short decisions that shape Stage 2. For each: agree, disagree, or discuss; add a note if you disagree. When done, press <i>Download results</i> and save as "
        "<code>experiments/qb_rules/v4/exp3_lom/stage1_r2/gate1/exp3_gate1_decisions.results.json</code>.</p>",
        codes=[["NOTE", "I added a note"]], verdicts=["agree", "disagree", "discuss"])
    print(len(cards), "cards;", len(dec), "decisions")


if __name__ == "__main__":
    main()
