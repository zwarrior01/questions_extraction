"""Run Exp 2 checks on a split of the corpus.

    python run.py dev    -> runs/dev.json   (cheap models; prompts may be revised ONCE afterwards, recorded in PREREG.md)
    python run.py test   -> runs/test.json  (frozen prompts; cheap models + GPT-5.6 Terra, Terra capped at USD 12)

Every model call is written to ../ledger/ledger.jsonl (kind ai_call, experiment exp2).
"""
import hashlib
import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent))
import checks  # noqa: E402
import llm  # noqa: E402  (v3/llm.py via checks' sys.path)
import measure  # noqa: E402

CHEAP = ["muse-spark-1.3-contributor", "deepseek-v4-flash"]
STRONG = "gpt-5.6-terra"
STRONG_CAP_USD = 12.0


def strong_spent():
    p = measure.PRICES[STRONG]
    return sum(u["in"] * p["in"] / 1e6 + u["out"] * p["out"] / 1e6 for u in llm.USAGE if u["model"] == STRONG)


def guarded(fn, *a):
    if a[-1] == STRONG or (len(a) > 2 and a[2] == STRONG):
        if strong_spent() >= STRONG_CAP_USD:
            return {"status": "skipped_cap", "flag": None}
    try:
        return fn(*a)
    except Exception as e:  # fail closed
        return {"status": "error", "flag": None, "evidence": str(e)[:200]}


def swapped(row):
    """The key moved to another option: (key+1) mod 4, as in v3/mutate.py, so every v3 'wrong key' is a computed
    misconception answer."""
    return (row["key_index"] + 1) % 4


def main(split, tag=None):
    tag = tag or split
    rows = [r for r in json.loads((HERE / "corpus.json").read_text()) if r["split"] == split]
    models = CHEAP + ([STRONG] if split == "test" else [])
    jobs = []
    for r in rows:
        for m in models:
            jobs.append((r["uid"], "critic", m, checks.critic, (r, m)))
            jobs.append((r["uid"], "extract", m, checks.extract, (r, m)))
        for m in CHEAP:
            jobs.append((r["uid"], "primed", m, checks.primed, (r, m)))
        if split == "test" and r["reading"] == "hidden":
            for m in models:
                jobs.append((r["uid"], "solve_orig", m, checks.solve, (r["text"], r["key_index"], m, r["uid"] + ":orig")))
                jobs.append((r["uid"], "solve_swap", m, checks.solve, (r["text"], swapped(r), m, r["uid"] + ":swap")))
    random.Random(7).shuffle(jobs)  # spread providers and keep the Terra cap from biasing one check
    t0 = time.time()
    with ThreadPoolExecutor(12) as ex:
        res = list(ex.map(lambda j: (j[0], j[1], j[2], guarded(j[3], *j[4])), jobs))
    out = {}
    for uid, check, model, r in res:
        out.setdefault(uid, {}).setdefault(check, {})[model] = r
    code = {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest()[:12] for f in ("checks.py", "constructs.py", "corpus.py", "run.py")}
    (HERE / "runs").mkdir(exist_ok=True)
    (HERE / "runs" / f"{tag}.json").write_text(json.dumps({"split": split, "code": code, "seconds": round(time.time() - t0), "results": out,
                                                             "usage": llm.usage_summary()}, indent=1, ensure_ascii=False))
    measure.log_ai_calls("exp2", tag, llm.USAGE)
    errs = sum(1 for _, _, _, r in res if r.get("status") != "ok")
    print(split, len(jobs), "jobs", errs, "not ok", round(time.time() - t0), "s")
    print(json.dumps(llm.usage_summary(), indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
