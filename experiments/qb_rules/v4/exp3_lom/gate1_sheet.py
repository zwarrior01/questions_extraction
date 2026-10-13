"""Gate 1 material: the onboarding agent's construct map as a timed review sheet, one card per skill.

    python gate1_sheet.py -> gate1/gate1_sheet.html (+ gate1/cards.json)

The owner decides per skill: approve / approve with edits / revise / drop, and ticks what is wrong. The agent's
coverage scores are NOT shown (they are the agent's claims, checked separately); only what the owner must approve.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "sheets"))
import build_sheet  # noqa: E402

CODES = [["T", "tested knowledge is wrong, vague or incomplete"], ["MISC", "a misconception is not one real students hold, or its wrong answer is wrong"],
         ["MISSING", "an important misconception or condition is missing"], ["SCOPE", "outside the syllabus or exam level"],
         ["SPLIT", "should be split into several skills"], ["MERGE", "duplicates or should merge with another skill"],
         ["LEVEL", "levels or difficulty drivers are wrong"], ["PHYS", "a physics statement is wrong"]]


def main():
    cm = json.loads((HERE / "stage1" / "construct_map.json").read_text())
    cards = []
    for n, s in enumerate(cm["skills"], 1):
        mis = [f"{m.get('belief', '')}  →  wrong answer: {m.get('error_operator', '')}" for m in s.get("misconceptions", [])]
        cards.append({"id": s["id"], "n": n, "kind": "card", "fields": [
            ["Skill", s.get("statement", "")], ["Must withhold (tested knowledge)", s.get("tested_knowledge", "")],
            ["May state", s.get("may_state", [])], ["Misconceptions", mis], ["Prerequisites", s.get("prerequisites", [])],
            ["Representations", s.get("representations", [])], ["Levels", s.get("levels", [])], ["Difficulty drivers", s.get("difficulty_drivers", [])],
            ["Exam relevance", s.get("exam_relevance", [])], ["Source", s.get("source", "")]]})
    out = HERE / "gate1"
    out.mkdir(exist_ok=True)
    (out / "cards.json").write_text(json.dumps(cards, indent=1, ensure_ascii=False))
    build_sheet.build(cards, out / "gate1_sheet.html", "exp3_gate1", f"Gate 1: Laws of Motion construct map ({len(cards)} skills)",
                      "<p><b>What this is.</b> An AI agent analysed the Laws of Motion chapter and proposed these assessable skills. Each card says "
                      "what a question must make the student supply (and so must never state), what it may state, and the mistakes its wrong options "
                      "will be built from. Approving a card approves the basis for every question generated for that skill.</p>"
                      "<p><b>Per card:</b> approve / approve with edits / revise / drop; tick what is wrong; note the change. Missing skills: add them in "
                      "the last card's note. The timer counts only active time.</p><p><b>When done:</b> <i>Download results</i> and save as "
                      "<code>experiments/qb_rules/v4/exp3_lom/gate1/exp3_gate1.results.json</code>.</p>",
                      codes=CODES, verdicts=["approve", "approve with edits", "revise", "drop"])
    print(len(cards), "cards")


if __name__ == "__main__":
    main()
