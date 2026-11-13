"""Run an API model as the solving model (the production loop): kit + question -> plan; failures get one repair call.

  python pilot/api_run.py <tag> <model> <effort> [--ids a,b]     e.g.  luna-low gpt-5.6-luna low
Writes runs_r0/<tag>/<id>.json (first answers), runs/<tag>/<id>.json (final), results/<tag>_r0.json and _r1.json,
and api_usage/<tag>.json (tokens and seconds per call). Uses the questions_extraction project's API client and keys.
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PROJ = os.path.expanduser("~/projects/questions_extraction")
sys.path.insert(0, ROOT)
sys.path.insert(0, PROJ)
from dotenv import load_dotenv                                   # noqa: E402
load_dotenv(os.path.join(PROJ, ".env"))
load_dotenv(os.path.join(PROJ, "backend", ".env"))
from backend.services.llm_providers import get_chat_client        # noqa: E402
from wsp.cli import check                                         # noqa: E402
from wsp.promptkit import repair_message                          # noqa: E402

QS = {q["id"]: q for q in json.load(open(os.path.join(HERE, "questions.json")))}
KIT = open(os.path.join(ROOT, "prompt", "SOLVER_PROMPT.md")).read()


def question_text(q):
    opts = ("\nOptions: " + "  ".join(f"({o['label']}) {o['text']}" for o in q["options"])) if q.get("options") else ""
    return f"Question id: {q['id']}\nSubject: {q['subject']}\nQuestion: {q['question']}{opts}"


def ask(model, effort, messages):
    t0 = time.perf_counter()
    meta = model.startswith(("muse", "llama"))          # Meta's endpoint has no JSON mode: the JSON comes as text
    kw = {} if meta else {"response_format": {"type": "json_object"}}
    r = get_chat_client("meta" if meta else "openai").chat.completions.create(model=model, reasoning_effort=effort,
                                                                              max_completion_tokens=32000, messages=messages, **kw)
    u = r.usage
    return r.choices[0].message.content or "", {"in": u.prompt_tokens, "out": u.completion_tokens, "s": round(time.perf_counter() - t0, 1),
                                                "finish": r.choices[0].finish_reason}


def parse(txt):
    t = (txt or "").strip()
    if not t.startswith("{"):                           # code fences or a sentence around the object
        a, b = t.find("{"), t.rfind("}")
        t = t[a:b + 1] if a >= 0 and b > a else t
    try:
        p = json.loads(t)
        return p if isinstance(p, dict) else None
    except Exception:
        return None


def solve(tag, model, effort, qid):
    q = QS[qid]
    msgs = [{"role": "system", "content": KIT}, {"role": "user", "content": question_text(q)}]
    txt, u0 = ask(model, effort, msgs)
    plan = parse(txt)
    os.makedirs(os.path.join(HERE, "runs_r0", tag), exist_ok=True)
    os.makedirs(os.path.join(HERE, "runs", tag), exist_ok=True)
    open(os.path.join(HERE, "runs_r0", tag, qid + ".json"), "w").write(txt)
    R0 = check(plan, q["key"]).report() if plan else {"ok": False, "errors": [{"code": "JSON", "where": "reply", "message": "the reply is not one JSON object.", "hint": "Answer with only the JSON object."}], "answers": {}}
    usage, R1 = [u0], R0
    if not R0["ok"]:                     # one stateless repair call: kit + question + old plan + the problems
        msgs2 = msgs + [{"role": "assistant", "content": txt}, {"role": "user", "content": repair_message(R0)}]
        txt, u1 = ask(model, effort, msgs2)
        usage.append(u1)
        plan = parse(txt) or plan
        R1 = check(plan, q["key"]).report() if plan else R0
    open(os.path.join(HERE, "runs", tag, qid + ".json"), "w").write(json.dumps(plan, indent=1, ensure_ascii=False) if plan else txt)
    return qid, R0, R1, usage


if __name__ == "__main__":
    tag, model, effort = sys.argv[1:4]
    ids = sys.argv[sys.argv.index("--ids") + 1].split(",") if "--ids" in sys.argv else list(QS)
    def safe(i):                         # an API refusal or error is one question's result, not the end of the batch
        try:
            return solve(tag, model, effort, i)
        except Exception as e:
            r = {"ok": False, "errors": [{"code": "API", "where": "call", "message": f"{type(e).__name__}: {str(e)[:300]}", "hint": ""}], "answers": {}}
            return i, r, r, [{"in": 0, "out": 0, "s": 0, "finish": "error"}]

    with ThreadPoolExecutor(6) as ex:
        out = list(ex.map(safe, ids))
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "api_usage"), exist_ok=True)
    json.dump({i: r0 for i, r0, _, _ in out}, open(os.path.join(HERE, "results", f"{tag}_r0.json"), "w"), indent=1, ensure_ascii=False, default=str)
    json.dump({i: r1 for i, _, r1, _ in out}, open(os.path.join(HERE, "results", f"{tag}_r1.json"), "w"), indent=1, ensure_ascii=False, default=str)
    json.dump({i: u for i, _, _, u in out}, open(os.path.join(HERE, "api_usage", f"{tag}.json"), "w"), indent=1)
    n0, n1 = sum(r["ok"] for _, r, _, _ in out), sum(r["ok"] for _, _, r, _ in out)
    tin = sum(c["in"] for _, _, _, u in out for c in u)
    tout = sum(c["out"] for _, _, _, u in out for c in u)
    print(f"{tag}: first pass {n0}/{len(out)}, after repair {n1}/{len(out)}; tokens in {tin}, out {tout}; "
          f"longest call {max(c['s'] for _, _, _, u in out for c in u)} s")
    for i, r0, r1, _ in out:
        if not r0["ok"]:
            print(" ", "REPAIRED" if r1["ok"] else "FAILED  ", i, "|", "; ".join(f"{e['code']}: {e['message'][:140]}" for e in r0["errors"])[:300])
        if not r1["ok"]:
            print("    still:", "; ".join(f"{e['code']}: {e['message'][:140]}" for e in r1["errors"])[:300])
