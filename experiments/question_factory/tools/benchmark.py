"""Benchmark: do the factory's questions read like real exam questions? Gemini (agy) judges them against the
owner's reference questions (PYQ sheets, Aakash) of the same chapter.

  python tools/benchmark.py <chapter folder> <refs folder> [--sets 1]
    -> <chapter>/auto/benchmark.json   per question: realism, difficulty against real ones, exam fit, tells; blind test
       <chapter>/auto/BENCHMARK.md     the summary

1. Side by side: each generated question with up to 3 real questions placed in its variant by the coverage audit
   (auto/coverage_refs.json; run tools/coverage.py first). Realism 1-5, easier/similar/harder, which exam it fits,
   what makes it read as generated.
2. Blind test: shuffled batches of 5 generated + 5 real questions, unlabelled; Gemini says which are generated and
   why. A detection rate near 50 % means our questions are indistinguishable from real ones.
The references are copyrighted: only ids, scores and Gemini's own words are written, never their text.
"""
import csv
import json
import os
import random
import subprocess
import sys

from common import dump, load
import auto
from coverage import read_refs

JUDGE_SCHEMA = {"type": "object", "required": ["rows"], "properties": {"rows": {"type": "array", "items": {
    "type": "object", "required": ["id", "realism", "difficulty", "exam_fit", "tells", "note"],
    "properties": {"id": {"type": "string"}, "realism": {"type": "integer"},
                   "difficulty": {"type": "string", "enum": ["easier", "similar", "harder"]},
                   "exam_fit": {"type": "string", "enum": ["NEET", "JEE Main", "JEE Advanced", "school only", "none"]},
                   "tells": {"type": "array", "items": {"type": "string"}}, "note": {"type": "string"}}}}}}

BLIND_SCHEMA = {"type": "object", "required": ["rows"], "properties": {"rows": {"type": "array", "items": {
    "type": "object", "required": ["id", "generated", "confidence", "why"],
    "properties": {"id": {"type": "string"}, "generated": {"type": "boolean"}, "confidence": {"type": "integer"},
                   "why": {"type": "string"}}}}}}

JUDGE = """You are an experienced NEET/JEE {subject} paper setter. Judge each NEW question below against REAL exam questions
of the same kind (given with it). Do not run commands or edit files.

For each new question give:
- realism (1-5): 5 = it could appear unchanged in a real NEET/JEE paper; 3 = right idea but it reads like a textbook
  or worksheet; 1 = it would never be set in an exam.
- difficulty compared with the real questions given: easier, similar or harder.
- exam_fit: the exam it best fits (NEET, JEE Main, JEE Advanced, school only, none).
- tells: what makes it read differently from real exam questions (e.g. "states many assumptions real papers leave
  implicit", "unusually long stem", "odd numbers", "options not in exam style"); empty if none.
- note: one sentence, in your own words.

Questions (JSON; "real" are the comparison questions):
{items}
"""

BLIND = """Some of these {n} {subject} questions are from real NEET/JEE papers and coaching material; others were written by an
AI question generator. For each, say whether you think it was generated (true/false), your confidence 1-5, and why in a
few words. Do not run commands or edit files.

Questions (JSON):
{items}
"""


def call(prompt, schema, room, model=None):
    auto.gate("gemini")
    sp = os.path.join(room, f"schema_{len(json.dumps(schema))}.json")
    dump(sp, schema)
    for _ in (1, 2):
        p = subprocess.run(["agy", "--model", model or auto.GEMINI_JUDGE, "--output-format", "json", "--json-schema", sp, "-p", prompt],
                           capture_output=True, text=True, timeout=900, cwd=room, env=auto.clean_env())
        for line in p.stdout.splitlines()[::-1]:
            if line.startswith("{"):
                try:
                    rows = (json.loads(line).get("structured_output") or {}).get("rows")
                    if rows:
                        return rows
                except ValueError:
                    pass
    return []


SUPS = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+"))


def plain(t):
    """the references are in an extraction's plain notation (10^5, m s^-1); ours are in Unicode: the blind test shows
    both the same way, so notation cannot give either away"""
    import re as _re
    t = _re.sub("[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+", lambda m: "^" + "".join(SUPS[c] for c in m.group(0)), t or "")
    return t.replace("×", "x").replace("−", "-").replace("’", "'").replace("$", "").replace("\\", "")


def ours(d, sets):
    rows = list(csv.DictReader(open(os.path.join(d, "export", "questions.csv"), newline="", encoding="utf-8")))
    return [{"id": r.get("tag") or r["variant"], "variant": r["variant"],
             "set": int(r.get("set") or 1), "question": r["question"], "options": [r[f"option_{i}"] for i in range(1, 5)],
             "figure": bool(r.get("figure_png"))} for r in rows if int(r.get("set") or 1) in sets]


SUBJ = "physics"


def main(d, folder, sets=(1,)):
    global SUBJ
    SUBJ = ((load(os.path.join(d, "chapter.json")) or {}).get("subject") or "physics").lower()
    random.seed(20261113)
    room = os.path.join(auto.RUNS, os.path.basename(d) + ".benchmark")
    os.makedirs(room, exist_ok=True)
    refs = {r["id"]: r for r in read_refs(folder)}
    cov = load(os.path.join(d, "auto", "coverage_refs.json"), [])
    by_var = {}
    for c in cov:
        if c["fit"] in ("exact", "partial") and c["ref"] in refs:
            by_var.setdefault(c["variant"], []).append((0 if c["fit"] == "exact" else 1, c["ref"]))
    gen = ours(d, sets)
    out = load(os.path.join(d, "auto", "benchmark.json"), {}) or {}
    judged = {r["id"]: r for r in out.get("judge", [])}
    # 1. side by side
    todo = [q for q in gen if q["id"] not in judged]
    import threading
    from concurrent.futures import ThreadPoolExecutor
    lock = threading.Lock()

    def judge(batch):
        items = []
        for q in batch:
            comp = [refs[x] for _, x in sorted(by_var.get(q["variant"], []))[:3]]
            items.append({"id": q["id"], "new": {"question": q["question"], "options": q["options"],
                                                  **({"note": "has a figure"} if q["figure"] else {})},
                          "real": [{"question": c["question"], "options": c["options"]} for c in comp] or "no real question of this kind found"})
        rows = call(JUDGE.format(subject=SUBJ, items=json.dumps(items, ensure_ascii=False)), JUDGE_SCHEMA, room)
        with lock:
            for r in rows:
                if r.get("id") in {q["id"] for q in batch}:
                    judged[r["id"]] = r
            out["judge"] = list(judged.values())
            dump(os.path.join(d, "auto", "benchmark.json"), out)
            print(f"judged {len(judged)}/{len(gen)}", flush=True)

    with ThreadPoolExecutor(auto.PARALLEL) as ex:
        list(ex.map(judge, [todo[i:i + 5] for i in range(0, len(todo), 5)]))
    # 2. blind test
    if not out.get("blind"):
        pool_real = random.sample(list(refs.values()), min(len(refs), len(gen)))
        blind = []
        for i in range(0, min(len(gen), len(pool_real)), 5):
            batch = [("gen", q) for q in gen[i:i + 5]] + [("real", r) for r in pool_real[i:i + 5]]
            random.shuffle(batch)
            items, truth = [], {}
            for j, (kind, q) in enumerate(batch):
                k = f"Q{j + 1}"
                truth[k] = (kind, q["id"])
                items.append({"id": k, "question": plain(q["question"]), "options": [plain(o) for o in q["options"]]})
            for r in call(BLIND.format(subject=SUBJ, n=len(items), items=json.dumps(items, ensure_ascii=False)), BLIND_SCHEMA, room, auto.GEMINI_SPOT):
                if r.get("id") in truth:
                    kind, qid = truth[r["id"]]
                    blind.append({"kind": kind, "qid": qid if kind == "gen" else qid.split(":")[0], "said_generated": r["generated"],
                                  "confidence": r.get("confidence"), "why": r.get("why", "")})
            print(f"blind {len(blind)} answers", flush=True)
        out["blind"] = blind
        dump(os.path.join(d, "auto", "benchmark.json"), out)
    report(d, gen, out)


def report(d, gen, out):
    J = out.get("judge", [])
    B = out.get("blind", [])
    n = len(J) or 1
    import collections
    real = [b for b in B if b["kind"] == "real"]
    g = [b for b in B if b["kind"] == "gen"]
    det = sum(1 for b in g if b["said_generated"]) / max(1, len(g))
    false = sum(1 for b in real if b["said_generated"]) / max(1, len(real))
    tells = collections.Counter(t.lower().strip() for r in J for t in r.get("tells", []))
    L = ["# Benchmark against real exam questions", "",
         f"{len(J)} generated questions judged side by side with real ones of the same kind (Gemini).", "",
         f"- realism (1-5): average {sum(r['realism'] for r in J) / n:.2f}; "
         + ", ".join(f"{k}: {v}" for k, v in sorted(collections.Counter(r['realism'] for r in J).items())),
         "- difficulty against the real ones: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(r['difficulty'] for r in J).most_common()),
         "- exam fit: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(r['exam_fit'] for r in J).most_common()),
         "", "## Blind test (real and generated mixed, unlabelled)", "",
         f"- generated questions spotted as generated: {det:.0%} of {len(g)}",
         f"- real questions wrongly called generated: {false:.0%} of {len(real)}",
         "- (a perfect disguise gives about the same rate for both)", "",
         "## Most common tells", ""] + [f"- {t} ({c})" for t, c in tells.most_common(15)] + [
         "", "## Lowest realism", ""] + [f"- {r['id']} ({r['realism']}, {r['difficulty']}, {r['exam_fit']}): {r['note']}" for r in sorted(J, key=lambda r: r["realism"])[:12]] + [
         "", "## Why generated questions were spotted (blind test)", ""] + [f"- {b['qid']}: {b['why']}" for b in g if b["said_generated"]][:15]
    open(os.path.join(d, "auto", "BENCHMARK.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L[:14]))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], tuple(int(x) for x in a[a.index("--sets") + 1].split(",")) if "--sets" in a else (1,))
