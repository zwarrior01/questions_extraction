"""Step D2: blind solve. A fresh Luna call sees only the question, its options and (for a figure) the data the figure
is drawn from, never the key or the explanation.
- Options that are numbers: the solver writes its own plan (the wordless kit), the program solves it and picks the
  option; that plan is also the question's wordless solution when it agrees with the key.
- Other questions: the solver answers with the option and a one-line reason.
Disagreement with the key = the item is flagged.

  python tools/blind.py <slug> [--workers 8]     -> bank.json gains "blind" per item
"""
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

from common import ask_json, chapter_dir, dump, load
from generate import KIT, wsp_check

CONCEPT = """You are a careful physics teacher. Solve the multiple-choice question below. Exactly one option is
correct. Think it through, then answer with ONE JSON object: {"answer": <1-4>, "reason": "<one sentence>",
"doubt": "<empty, or what is ambiguous or wrong in the question>"}."""


def stem(it):
    t = it["question"]
    if isinstance(it.get("figure"), dict):
        t += "\n\n[The question shows a figure, drawn from this data: " + json.dumps(it["figure"], ensure_ascii=False) + "]"
    return t


def solve(b, ledger):
    it = b["item"]
    opts = it["options"]
    from generate import numeric_options
    numeric = numeric_options(opts)
    if numeric:
        q = (f"Question id: {b['id']}\nSubject: physics\nQuestion: {it['question']}\nOptions: " +
             "  ".join(f"({'abcd'[i]}) {o}" for i, o in enumerate(opts)))
        plan, raw, u = ask_json(KIT, q, effort="medium", tag=f"blind {b['variant']}", ledger=ledger)
        if not plan:
            return {"kind": "plan", "ok": False, "why": "no JSON"}
        plan["question"] = it["question"]
        R = wsp_check(plan)
        rep = R.report()
        if not rep["ok"]:                       # one repair call with the exact problems, as in the production loop
            from wsp.promptkit import repair_message
            plan2, raw2, u2 = ask_json(KIT, q + "\n\n## Your plan\n" + json.dumps(plan, ensure_ascii=False) + "\n\n" + repair_message(rep),
                                       effort="medium", tag=f"blind repair {b['variant']}", ledger=ledger)
            if plan2:
                plan2["question"] = it["question"]
                plan, R = plan2, wsp_check(plan2)
                rep = R.report()
        if not rep["ok"]:
            return {"kind": "plan", "ok": False, "why": "; ".join(e["code"] + ": " + e["message"] for e in rep["errors"])[:600], "plan": plan}
        chosen = R.model.get("chosen")
        pick = "abcd".index(chosen) + 1 if chosen else None
        return {"kind": "plan", "ok": True, "answer": pick, "agrees": pick == it["answer"], "plan": plan,
                "values": {k: f"{a['tex']} {a['unit']}" for k, a in rep["answers"].items()}}
    q = stem(it) + "\n\n" + "\n".join(f"({i + 1}) {o}" for i, o in enumerate(opts))
    res, raw, u = ask_json(CONCEPT, q, effort="medium", tag=f"blind {b['variant']}", ledger=ledger)
    if not res or not isinstance(res.get("answer"), int):
        return {"kind": "reason", "ok": False, "why": "no answer"}
    return {"kind": "reason", "ok": True, "answer": res["answer"], "agrees": res["answer"] == it["answer"],
            "reason": res.get("reason", ""), "doubt": res.get("doubt", "")}


if __name__ == "__main__":
    slug = sys.argv[1]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 8
    d = chapter_dir(slug)
    bank = load(f"{d}/bank.json")
    todo = [b for b in bank if not (b.get("blind") or {}).get("ok")]
    with ThreadPoolExecutor(workers) as ex:
        for b, res in zip(todo, ex.map(lambda b: solve(b, f"{d}/usage.json"), todo)):
            b["blind"] = res
            print(b["variant"], res.get("kind"), "agrees" if res.get("agrees") else ("DISAGREES" if res.get("ok") else "FAILED: " + res.get("why", "")[:160]),
                  ("| doubt: " + res["doubt"][:120]) if res.get("doubt") else "", flush=True)
    dump(f"{d}/bank.json", bank)
