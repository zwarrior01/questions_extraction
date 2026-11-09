"""Pilot runner: solving models write plans, the program checks them, failures get a repair round.

  python pilot/run.py tasks                      write the task prompt for every question (tasks/<id>.txt)
  python pilot/run.py score <model> <round>      check runs/<model>/<id>.json (round 0 = first answer), write
                                                 results/<model>_r<round>.json and repair/<model>/<id>.txt for failures
  python pilot/run.py summary <model> ...        first-pass / after-repair / needs-human rates
The answer key is used only by the checker (never shown to the model); a key mismatch is reported to the model
as "no answer matches the expected answer for <part>", as it would be in production with book answers.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from wsp.cli import check                      # noqa: E402
from wsp.promptkit import repair_message       # noqa: E402

QS = {q["id"]: q for q in json.load(open(os.path.join(HERE, "questions.json")))}
KIT = os.path.join(ROOT, "prompt", "SOLVER_PROMPT.md")

TASK = """You are being tested as the solving model of an automated pipeline. Follow these rules strictly.
1. Read the file {kit} (your instructions). Do not open, read, list or search any other file, and do not run commands.
2. Write the plan for the question below, following the instructions exactly.
3. Save ONLY the JSON object with the Write tool to: {out}
4. Reply with the single word: done

Question id: {id}
Subject: {subject}
Question: {question}{options}
"""

REPAIR_TASK = """You are being tested as the solving model of an automated pipeline. Follow these rules strictly.
1. Read the file {kit} (your instructions), then your previous plan {out}, then the problems found in it {rep}.
   Do not open, read, list or search any other file, and do not run commands.
2. Fix every problem and save the complete corrected plan (ONLY the JSON object) with the Write tool to: {out}
3. Reply with the single word: done

Question id: {id}
Subject: {subject}
Question: {question}{options}
"""


def opts(q):
    if not q.get("options"):
        return ""
    return "\nOptions: " + "  ".join(f"({o['label']}) {o['text']}" for o in q["options"])


def task(qid, model):
    q = QS[qid]
    return TASK.format(kit=KIT, out=os.path.join(HERE, "runs", model, qid + ".json"), id=qid, subject=q["subject"], question=q["question"], options=opts(q))


def repair_task(qid, model):
    q = QS[qid]
    return REPAIR_TASK.format(kit=KIT, out=os.path.join(HERE, "runs", model, qid + ".json"), rep=os.path.join(HERE, "repair", model, qid + ".txt"),
                              id=qid, subject=q["subject"], question=q["question"], options=opts(q))


def score(model, rnd, runs="runs"):
    res = {}
    os.makedirs(os.path.join(HERE, "repair", model), exist_ok=True)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    for qid, q in QS.items():
        p = os.path.join(HERE, runs, model, qid + ".json")
        if not os.path.exists(p):
            res[qid] = {"ok": False, "errors": [{"code": "NO_PLAN", "where": "", "message": "no plan file", "hint": ""}]}
            continue
        try:
            plan = json.load(open(p))
        except Exception as e:
            res[qid] = {"ok": False, "errors": [{"code": "JSON", "where": "file", "message": f"the file is not valid JSON ({e}).", "hint": "Write only the JSON object."}]}
        else:
            if isinstance(plan, dict) and plan.get("question") and plan["question"].strip() != q["question"].strip():
                pass
            R = check(plan, q["key"]) if isinstance(plan, dict) else None
            res[qid] = R.report() if R else {"ok": False, "errors": [{"code": "JSON", "where": "file", "message": "the file is not one JSON object.", "hint": ""}]}
        rp = os.path.join(HERE, "repair", model, qid + ".txt")
        if not res[qid]["ok"]:
            open(rp, "w").write(repair_message(res[qid]))
        elif os.path.exists(rp):
            os.remove(rp)
    json.dump(res, open(os.path.join(HERE, "results", f"{model}_r{rnd}.json"), "w"), indent=1, ensure_ascii=False, default=str)
    ok = [k for k, v in res.items() if v["ok"]]
    print(f"{model} round {rnd}: {len(ok)} of {len(res)} pass")
    for k, v in res.items():
        if not v["ok"]:
            print("  FAIL", k, "|", "; ".join(f"{e['code']}: {e['message']}" for e in v["errors"])[:300])
    return res


def summary(models):
    for m in models:
        rounds = sorted(int(f.split("_r")[1].split(".")[0]) for f in os.listdir(os.path.join(HERE, "results")) if f.startswith(m + "_r"))
        first = json.load(open(os.path.join(HERE, "results", f"{m}_r0.json")))
        last = json.load(open(os.path.join(HERE, "results", f"{m}_r{rounds[-1]}.json")))
        n = len(first)
        f_ok = sum(v["ok"] for v in first.values())
        l_ok = sum(v["ok"] for v in last.values())
        print(f"{m}: first pass {f_ok}/{n} ({100 * f_ok / n:.0f} %), after {rounds[-1]} repair round(s) {l_ok}/{n} ({100 * l_ok / n:.0f} %), needs human {n - l_ok}")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "tasks":
        for m in sys.argv[2:]:
            os.makedirs(os.path.join(HERE, "runs", m), exist_ok=True)
            os.makedirs(os.path.join(HERE, "tasks", m), exist_ok=True)
            for qid in QS:
                open(os.path.join(HERE, "tasks", m, qid + ".txt"), "w").write(task(qid, m))
        print("tasks written")
    elif cmd == "repairtasks":
        m = sys.argv[2]
        for qid in QS:
            if os.path.exists(os.path.join(HERE, "repair", m, qid + ".txt")):
                print("=====", qid)
                print(repair_task(qid, m))
    elif cmd == "score":
        score(sys.argv[2], int(sys.argv[3]), *sys.argv[4:5])      # optional runs folder (runs_r0 keeps first answers)
    elif cmd == "summary":
        summary(sys.argv[2:])
