"""Export v3 items to the production question-object shape (the q_obj built in
backend/services/llm_generation_service.py: question_text, question_type, question_data, options, correct_answer,
explanation{summary, definition, steps[{step_number, title, text}], common_mistake}, design, quality_flags).

Writes a JSON file only. Nothing is inserted into any database or staged table.

    python export.py runs/eval.json   -> runs/eval.export.json

Extra fields kept for the interactive solver (not read by production today):
  design.guided_steps  each step's prompt, its checkable answer and the named wrong answers (slips) with feedback,
                       i.e. what a guided flow needs to give targeted feedback;
  design.distractors   which named mistake produces each wrong option.
UM steps such as 'write the dimensions of surface tension' need an answer type the guided engine does not have yet
(a dimension vector); see REPORT.md.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent


def to_q_obj(it, number):
    p, r = it["problem"], it["realized"]
    texts = [o["text"] for o in p["options"]]
    key_letter = "ABCD"[p["key_index"]]
    steps = [{"step_number": i + 1, "title": f"Step {i + 1}", "text": s["say"] + (f" ${s['answer_tex']}$" if s.get("answer_tex") and not s["answer_tex"].startswith("$") else (" " + s["answer_tex"] if s.get("answer_tex") else ""))}
             for i, s in enumerate(p["steps"])]
    return {
        "question_number": str(number),
        "question_text": r["stem"],
        "question_type": "mcq",
        "format": "single_correct",
        "question_data": {"options": texts, "correct_answer": texts[p["key_index"]]},
        "options": [{"label": "ABCD"[i], "text": t} for i, t in enumerate(texts)],
        "correct_answer": key_letter,
        "answer_key": key_letter,
        "explanation": {"summary": p["explanation_summary"], "definition": "", "steps": steps, "common_mistake": p["common_mistake"]},
        "design": {"pipeline": "qb_rules/v3", "item_model": p["model"], "variant": p["variant"], "rule_ids": p["rule_ids"],
                   "level_target": p["level_target"], "difficulty_drivers": p["difficulty_drivers"], "signature": p["signature"],
                   "distractors": [{"option": "ABCD"[i], "error_id": o["error_id"], "feedback": o["why"]} for i, o in enumerate(p["options"])],
                   "guided_steps": p["steps"], "seed": it["seed"], "verification": it.get("decision")},
        "quality_flags": [] if it.get("decision", {}).get("status") == "auto_pass" else [it.get("decision", {}).get("status")],
        "status": "draft_unreviewed",
    }


if __name__ == "__main__":
    src = Path(sys.argv[1])
    data = json.loads(src.read_text())
    out = [to_q_obj(it, i + 1) for i, it in enumerate(i for i in data["items"] if i.get("realized"))]
    dst = src.with_suffix(".export.json")
    dst.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(f"{len(out)} items -> {dst}")
