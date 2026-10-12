"""Generate and verify a v3 batch.

    python run.py dev  --per-model 2 --seed0 0          # development run (prompt and check debugging)
    python run.py eval --per-model 6 --seed0 100000     # pre-registered evaluation run (see PREREG.md)

Each item: code builds the Problem (seeded, reproducible), Muse writes the stem (up to 2 rewrites on a surface
failure, with the failure reasons passed back), then generic, record and cross-vendor checks run. Output:
runs/<name>.json with every record, every model reply, the decision, usage and the code hashes.
"""
import argparse
import hashlib
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "models"))
import llm  # noqa: E402
import realize  # noqa: E402
import verify  # noqa: E402
from common import rng_for  # noqa: E402
import dim_power, unit_sys, err_prop, abs_unc, sigfig, dim_const, dim_equiv  # noqa: E402

MODELS = {"dim_power": dim_power, "unit_sys": unit_sys, "err_prop": err_prop, "abs_unc": abs_unc, "sigfig": sigfig,
          "dim_const": dim_const, "dim_equiv": dim_equiv}
SKILL = {"dim_power": "infer the exponents of a power law from dimensional homogeneity", "unit_sys": "convert a value between systems of units using its dimensions",
         "err_prop": "propagate maximum errors through a product of powers", "abs_unc": "combine maximum absolute errors in a sum or difference",
         "sigfig": "report a calculated result with the correct significant figures", "dim_const": "find the dimensions of constants using dimensional homogeneity",
         "dim_equiv": "compare dimensions of physical quantities"}


def code_hashes():
    files = sorted([*HERE.glob("*.py"), *(HERE / "models").glob("*.py")])
    return {f.name if f.parent == HERE else f"models/{f.name}": hashlib.sha256(f.read_bytes()).hexdigest()[:16] for f in files}


def one(job):
    mname, seed, variant = job
    p = MODELS[mname].generate(rng_for(seed), variant=variant)
    if not p:
        return {"model": mname, "seed": seed, "status": "no_problem"}
    tag = f"{mname}:{seed}"
    attempts, avoid, realized = [], None, None
    for k in range(3):
        realized, raw = realize.write(p, tag, avoid)
        if not realized:
            attempts.append({"error": raw[:300]})
            continue
        rec = verify.record_checks(p, realized)
        attempts.append({"template": realized["template"], "record_checks": rec})
        bad = [f"{c}: {d}" for c, (s, d) in rec.items() if s == "fail"]
        if not bad:
            break
        avoid = bad
    if not realized:
        return {"model": mname, "seed": seed, "problem": p, "attempts": attempts, "decision": {"status": "writer_failed"}}
    options = [o["text"] for o in p["options"]]
    gen = verify.generic_checks(realized["stem"], options, p["key_index"])
    rec = verify.record_checks(p, realized)
    if any(s == "fail" for s, _ in rec.values()):
        return {"model": mname, "seed": seed, "problem": p, "realized": realized, "attempts": attempts, "generic": gen, "record": rec,
                "decision": {"status": "surface_fail", "hard": [c for c, (s, _) in rec.items() if s == "fail"]}}
    ask = verify.ask_roundtrip(realized["stem"], p["ask"], p["ask_alternatives"], tag, seed)
    solves = verify.blind_solves(realized["stem"], options, p["key_index"], tag)
    crit = verify.critic(realized["stem"], options, p["key_index"], SKILL[mname], tag)
    dec = verify.decide(gen, rec, ask, solves, crit)
    return {"model": mname, "seed": seed, "problem": p, "realized": realized, "attempts": attempts, "generic": gen, "record": rec,
            "ask_roundtrip": ask, "solves": solves, "critic": crit, "decision": dec}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--per-model", type=int, default=2)
    ap.add_argument("--seed0", type=int, default=0)
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    jobs = []
    for mname in a.models.split(","):
        for i in range(a.per_model):
            jobs.append((mname, a.seed0 + i, None))
    t0 = time.time()
    with ThreadPoolExecutor(a.workers) as ex:
        items = list(ex.map(one, jobs))
    out = {"name": a.name, "created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "seconds": round(time.time() - t0, 1),
           "writer": realize.WRITER, "extractor": verify.EXTRACTOR, "solvers": verify.SOLVERS, "critic": verify.CRITIC,
           "code_sha256_16": code_hashes(), "jobs": jobs, "items": items, "usage": llm.USAGE, "usage_summary": llm.usage_summary()}
    (HERE / "runs").mkdir(exist_ok=True)
    (HERE / "runs" / f"{a.name}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    from collections import Counter
    print(Counter(i.get("decision", {}).get("status", i.get("status")) for i in items))
    for i in items:
        d = i.get("decision", {})
        print(i["model"], i["seed"], d.get("status"), d.get("hard") or "", d.get("cues") or "", d.get("solver_disagree") or "", d.get("critic_flags") or "")


if __name__ == "__main__":
    main()
