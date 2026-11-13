"""A factory question -> its worked solution for the "Check solution" page (schema qx-solution 3.2, the format
experiments/solution_player/tools/intake.py loads), and the page's own checks on it, with no database.

The writer gives each item a "solution":
  {"title": "...", "ask": "...", "plan": "...", "steps": [{"title": "...", "lines": ["...", ...]}, ...],
   "mistake": "...", "remember": "..."}
and a reason for every wrong option ("distractors": {"2": "...", ...}). Items written before solutions were asked
for (the first pilot) fall back to one step made of their explanation.

  spec(item, meta, sid)  -> the 3.2 spec        check(spec) -> [problems]
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SP_TOOLS = os.path.join(REPO, "experiments", "solution_player", "tools")
sys.path.insert(0, SP_TOOLS)

LIMITS = {"title": 80, "ask": 200, "plan": 300, "mistake": 400, "remember": 300, "line": 400, "why_wrong": 300, "meta_title": 90}


def spec(item, meta, sid="QFAC_Q001"):
    """meta: {subject, chapter, subtopic, class, variant_name}"""
    sol = item.get("solution") or {}
    n = item["answer"]
    dist = item.get("distractors") or {}
    q = {"type": "mcq", "stem": [s for s in item["question"].split("\n") if s.strip()],
         "options": [dict({"text": o}, **({"why_wrong": dist[str(i + 1)][:LIMITS["why_wrong"]]} if i + 1 != n and dist.get(str(i + 1)) else {}))
                     for i, o in enumerate(item["options"])],
         "answer": n}
    if isinstance(item.get("figure"), dict) and item["figure"].get("fig"):
        q["figure"] = {k: item["figure"][k] for k in ("fig", "params") if k in item["figure"]}   # the schema takes no caption here
    if sol.get("steps"):
        steps = [{"title": st.get("title", "")[:LIMITS["title"]], "blocks": [{"tool": "text", "data": {"lines": st.get("lines", [])}}]}
                 for st in sol["steps"]]
    else:                                     # first-pilot items: the explanation as one step
        lines = item.get("explanation") or ["See the working."]
        steps = [{"title": "Solution", "blocks": [{"tool": "text", "data": {"lines": lines[i:i + 6]}}]} for i in range(0, len(lines), 6)]
    chip = " · ".join(x for x in (meta.get("subject"), meta.get("chapter"), meta.get("subtopic")) if x)
    out = {"schema": "qx-solution", "schema_version": "3.2", "question_id": sid,
           "meta": {"title": (sol.get("title") or meta.get("variant_name") or "Practice question")[:LIMITS["meta_title"]],
                    "chip": chip[:90], "subject": meta.get("subject", ""),
                    **({"chapter": meta["chapter"]} if meta.get("chapter") else {}),
                    **({"subtopic": meta["subtopic"]} if meta.get("subtopic") else {}),
                    **({"class": int(meta["class"])} if str(meta.get("class", "")).isdigit() else {})},
           "question": q,
           "ask": (sol.get("ask") or "Which option is correct?")[:LIMITS["ask"]],
           "steps": steps,
           "answer": {"option": n},
           "gate": {"seconds": 8, "text": "Think how you would answer first."}}
    for k in ("plan", "mistake", "remember"):
        if sol.get(k):
            out[k] = sol[k][:LIMITS[k]]
    return out


def check(sp):
    """the page's own checks (schema, tools, figure, answer, LaTeX) -> problems ([] = it would build)"""
    import io
    import blocks
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    try:
        rep, _ = blocks.run_checks(sp, sp.get("question_id", "QFAC_Q001"))
    finally:
        sys.stdout = old
    return [f"{e[0]}: {e[1]}" if isinstance(e, (list, tuple)) else str(e) for e in rep.errors]


def solution_problems(item):
    """what the writer must fix in an item's solution (before any spec is built)"""
    P, sol = [], item.get("solution")
    if not isinstance(sol, dict):
        return ["no solution: give {title, ask, plan, steps: [{title, lines}], mistake, remember}"]
    for k in ("title", "ask", "plan", "mistake", "remember"):
        if not sol.get(k):
            P.append(f"solution.{k} is missing")
        elif len(sol[k]) > LIMITS.get(k, 400):
            P.append(f"solution.{k} is longer than {LIMITS.get(k)} characters")
    steps = sol.get("steps") or []
    if not 1 <= len(steps) <= 8:
        P.append("solution.steps: 1-8 steps")
    for i, st in enumerate(steps):
        if not st.get("title") or len(st["title"]) > 80:
            P.append(f"solution.steps[{i}].title: 1-80 characters")
        ls = st.get("lines") or []
        if not 1 <= len(ls) <= 6 or any(len(l) > 400 for l in ls):
            P.append(f"solution.steps[{i}].lines: 1-6 lines of at most 400 characters")
        if any(l.count("$") % 2 for l in ls):
            P.append(f"solution.steps[{i}]: a $ without its pair")
    wrong = [str(i + 1) for i in range(len(item.get("options", []))) if i + 1 != item.get("answer")]
    miss = [k for k in wrong if not (item.get("distractors") or {}).get(k)]
    if miss:
        P.append(f"distractors: say why option(s) {', '.join(miss)} are wrong")
    return P
