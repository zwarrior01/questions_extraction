"""The teacher agent's question maker: ONE fresh MCQ of one variant, for one student.

main_server's live teacher (example/cohort/live_teacher.py) calls this when its plan would repeat a question the
student has already answered: every factory variant has only two questions (one to learn on, one for the retry), so the
next-day, weekly and monthly checks soon run out of fresh forms of the same kind. Instead of repeating, the teacher
asks for a new question of the SAME variant, written and checked exactly like the factory's own:

  writer  generate.SYSTEM (+ the plan format)  one variant only, told which questions the student has already seen
          and which mistakes the student made on this skill (the wrong options are built from them where they fit)
  checks  generate.check_item: options, stem length, solution fields, and for a numerical the plan is SOLVED BY
          CODE and must pick the keyed option; up to two repair rounds with the exact problems
  blind   blind.solve: a fresh call sees only the question and options and must reach the keyed answer
  page    solution32.spec + solution32.check: the "Check solution" page's spec, built only if the page would render

Nothing is written to the database here: the caller inserts the question for that one student and publishes the
solution. Models: the factory's API model (QF_MODEL, default gpt-5.6-luna, the owner's live model); never Astra.
Variants that need a figure are refused (a figure needs the factory's render step).

  python tools/student_question.py --chapter-dir <run>/chapters/<slug> --variant A1.2 \
         [--avoid-file seen.json] [--mistakes "adds the two pulls;halves the area"] [--student <id>] [--effort medium]
  -> one JSON object on stdout: {"ok": true, "item": {...}, "solution": {...3.2 spec...}, "blind": {...},
                                 "variant": {...}, "usage": {...}}   or {"ok": false, "why": "..."}
"""
import json
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)

from common import ask_json, canonical_subject, load   # noqa: E402

MAX_ROUNDS = 2          # repair rounds after the first writing (the factory uses 2 per level as well)


def _find(tree, code):
    for m in tree.get("models", []):
        for lv in m.get("levels", []):
            for v in lv.get("variants", []):
                if v.get("code") == code:
                    return m, lv, v
    return None, None, None


def _context(d, ch):
    """the factory's chapter settings for the checks (qf.py chapter_context, from a folder instead of a slug)"""
    import generate
    generate.SUBJECT = (canonical_subject(ch.get("subject")) or "physics").lower()
    prof = load(os.path.join(d, "refs", "profile.json"))
    if prof and prof.get("stem_words"):
        sw = prof["stem_words"]
        generate.STEM_MAX = max(28, round(1.4 * sw["q3"]))
        generate.STEM_MEDIAN = sw["median"]
    return generate


def make(chapter_dir, variant, avoid=(), mistakes=(), student="", effort="medium"):
    tree = load(os.path.join(chapter_dir, "pattern_tree.json"))
    ch = load(os.path.join(chapter_dir, "chapter.json"))
    if not tree or not ch:
        return {"ok": False, "why": f"no pattern_tree.json / chapter.json in {chapter_dir}"}
    model, level, v = _find(tree, variant)
    if v is None:
        return {"ok": False, "why": f"variant {variant} is not in this chapter's tree"}
    if v.get("figure"):
        return {"ok": False, "why": "this variant needs a figure (factory render step), not made on demand"}
    generate = _context(chapter_dir, ch)
    import blind
    import solution32

    subject = canonical_subject(ch.get("subject")) or "Physics"
    one = dict(level, variants=[v])
    user = generate.level_input(one, model, ch, [])
    bank = load(os.path.join(chapter_dir, "bank.json"), []) or []
    used = [b["item"] for b in bank if b.get("variant") == variant and isinstance(b.get("item"), dict)]
    seen = [{"question": it.get("question"), "options": it.get("options")} for it in used]
    seen += [{"question": s} for s in avoid if s]
    user += ("\n\n## Questions of this variant that already exist (the student has seen some of them)\n" + json.dumps(seen, ensure_ascii=False) +
             "\n\nWrite a NEW question of the same variant: same skill and difficulty, a different situation and different "
             "numbers or examples, and a DIFFERENT correct answer (another value, statement or example). It must not be "
             "answerable by remembering any of the questions above.")
    if mistakes:
        user += ("\n\n## Mistakes this student made on this skill\n" + "\n".join(f"- {m}" for m in mistakes) +
                 "\n\nWhere one fits this question, make a wrong option from it (the student who still thinks this way picks it).")
    system = (f"Subject: {subject}. Where the rules below say physics, read {subject}.\n\n" + generate.SYSTEM +
              "\n\n# The plan format (numerical questions)\n\n" + generate.PLAN_FORMAT)
    usage, best, msg = [], None, user
    for r in range(MAX_ROUNDS + 1):
        res, raw, u = ask_json(system, msg, effort=effort, tag=f"student {variant} r{r}")
        usage.append(u)
        items = [it for it in (res or {}).get("items", []) if isinstance(it, dict)]
        it = next((x for x in items if x.get("variant") == variant), items[0] if items else None)
        if it is None:
            problems = ["no item was written"]
        else:
            it["variant"] = variant
            if it.get("figure"):
                problems = ["no figure: write the question so it is complete in words (figure null)"]
            else:
                problems, solved = generate.check_item(it, variant, {})
            best = {"item": it, "problems": problems}
        if not problems:
            break
        msg = (user + "\n\n## Your previous item failed the program's checks\n" + json.dumps(best["item"] if best else None, ensure_ascii=False) +
               "\n\n## Problems found\n" + "\n".join(f"- {p}" for p in problems) + "\n\nWrite the corrected item. Same JSON format.")
    if not best or best["problems"]:
        return {"ok": False, "why": "checks failed: " + "; ".join((best or {}).get("problems") or ["nothing written"])[:600],
                "usage": _sum(usage)}
    it = best["item"]
    b = {"id": f"student-{variant}", "variant": variant, "item": it}
    bl = blind.solve(b, None)
    usage.append({"tag": "blind"})
    if not (bl.get("ok") and bl.get("agrees")):
        return {"ok": False, "why": f"the blind solver did not reach the key: {json.dumps(bl, ensure_ascii=False)[:400]}",
                "usage": _sum(usage)}
    subs = {s["id"]: s["name"] for t in ch.get("topics", []) for s in t.get("subtopics", [])}
    meta = {"subject": subject, "chapter": ch.get("chapter"), "subtopic": subs.get((v.get("subtopic_ids") or [None])[0]),
            "class": ch.get("class", ""), "variant_name": v.get("name")}
    sp = solution32.spec(it, meta, sid="QSTU_Q001")
    sp_problems = solution32.check(sp)
    return {"ok": True, "item": it, "solution": sp if not sp_problems else None, "solution_problems": sp_problems,
            "blind": {k: bl.get(k) for k in ("kind", "answer", "agrees", "reason", "values")},
            "variant": {"code": variant, "name": v.get("name"), "level": level.get("code"), "model": model.get("code"),
                        "role": v.get("role"), "difficulty": v.get("difficulty"), "nature": v.get("nature"),
                        "subtopic_ids": v.get("subtopic_ids") or []},
            "student": student, "usage": _sum(usage)}


def _sum(usage):
    calls = [u for u in usage if "in" in u]
    return {"calls": len(usage), "in": sum(u["in"] for u in calls), "out": sum(u["out"] for u in calls),
            "model": calls[0]["model"] if calls else None}


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, dflt=None: a[a.index(k) + 1] if k in a else dflt
    if not opt("--chapter-dir") or not opt("--variant"):
        sys.exit(__doc__)
    avoid = load(opt("--avoid-file"), []) if opt("--avoid-file") else []
    mistakes = [m.strip() for m in (opt("--mistakes") or "").split(";") if m.strip()]
    try:
        out = make(os.path.expanduser(opt("--chapter-dir")), opt("--variant"), avoid, mistakes, opt("--student", ""),
                   opt("--effort", "medium"))
    except Exception as e:                      # the caller reads one JSON object, whatever happens
        out = {"ok": False, "why": f"{type(e).__name__}: {e}"[:600]}
    print(json.dumps(out, ensure_ascii=False))
