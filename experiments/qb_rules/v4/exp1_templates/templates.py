"""Exp 1: reusable wording templates vs per-item wording, on three v3 generators (err_prop, unit_sys, sigfig).

    python templates.py draft   -> runs/templates.json  (Muse drafts K=3 templates per sampled signature, one call each;
                                                          each template is checked on 5 other instances of its signature)
    python templates.py items   -> runs/items.json      (new problems; arm A = per-item Muse wording as in v3,
                                                          arm B = an approved-by-checks template filled by code, no model call)

Seeds 200000+ (never used before). Signatures are sampled with a fixed seed, 4 per generator.
"""
import json
import random
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
V3 = HERE.parents[1] / "v3"
sys.path.insert(0, str(V3)); sys.path.insert(0, str(V3 / "models")); sys.path.insert(0, str(HERE.parent))
import llm  # noqa: E402
import realize  # noqa: E402
import verify  # noqa: E402
from common import rng_for  # noqa: E402
import run as v3run  # noqa: E402
import measure  # noqa: E402

GENS = ["err_prop", "unit_sys", "sigfig"]
SIGS_PER_GEN, K, SEED0, POOL = 4, 3, 200000, 1500
WRITER = realize.WRITER

TEMPLATE_SYS = realize.SYSTEM.replace(
    "You write the question text (stem) of ONE multiple-choice physics question",
    "You write REUSABLE question-text templates for ONE kind of multiple-choice physics question").replace(
    'Return ONLY a JSON object: {"stem": "...", "scenario_words": ["3 to 5 nouns naming the situation"]}',
    """The same template will be reused with DIFFERENT values in the slots, so never refer to a particular value, size
or comparison between values (e.g. do not say 'the larger reading' or 'the small error').
Write THREE templates that differ in sentence structure and order of information (not just synonyms), all obeying the
rules above. Return ONLY a JSON object: {"templates": ["...", "...", "..."]}""")


def pool():
    """Problems for seeds SEED0..SEED0+POOL, grouped by generator and signature."""
    by = {}
    for g in GENS:
        for s in range(SEED0, SEED0 + POOL):
            p = v3run.MODELS[g].generate(rng_for(s))
            if p:
                by.setdefault(g, {}).setdefault(p["signature"], []).append((s, with_context_slot(p)))
    return by


def with_context_slot(p):
    """unit_sys varies the everyday object (kettle, car engine, fan) inside one signature. The first version of this
    experiment added a {context} slot for it; that duplicated the {quantity} slot, which already names the object
    ('the viscosity of glycerine'), and every unit_sys template repeated the object (experimenter error, see
    FINDINGS.md). Now only the brief is made object-neutral, so a template cannot name one particular object."""
    if p["model"] != "unit_sys":
        return p
    import copy
    q = copy.deepcopy(p)
    q["brief"] = {**q["brief"], "situation": "a physical quantity of an everyday object (the slot {quantity} names both), and a system of units with different base units (only the listed base units differ from SI; others are as in SI)"}
    q["_original"] = p
    return q


def slotset(p):
    return tuple(sorted(f["slot"] for f in p["facts"]))


def check_template(tpl, p):
    tpl = tpl.strip()
    tpl = tpl[:1].upper() + tpl[1:]
    stem = realize.fill(tpl, p)
    stem = stem[:1].upper() + stem[1:] if stem[:1].isalpha() else stem  # a template may begin with a slot
    realized = {"template": tpl, "stem": stem}
    rec = verify.record_checks(p, realized)
    gen = verify.generic_checks(realized["stem"], [o["text"] for o in p["options"]], p["key_index"])
    plain = re.sub(r"\$[^$]*\$", " MATH ", stem).lower()
    dup = re.findall(r"\b(the|a|an)\s+(the|a|an)\b", plain)
    bad = [f"{c}: {d}" for c, (s, d) in rec.items() if s == "fail"] + ([f"G7_doubled_words: {dup[:3]}"] if dup else []) + ([gen["G6_tex_outside_math"][1]] if gen["G6_tex_outside_math"][0] == "flag" else [])
    return realized, bad


def draft(only=None):
    by = pool()
    rng = random.Random(20261013)
    chosen = []
    for g in GENS:
        sigs = sorted(s for s, v in by[g].items() if len(v) >= 9)  # need 1 drafting + 5 checking + 3 item instances
        for sig in rng.sample(sigs, min(SIGS_PER_GEN, len(sigs))):
            if only is None or g in only:
                chosen.append((g, sig))

    def one(gs):
        g, sig = gs
        inst = by[g][sig]
        rep_seed, rep = inst[0]
        out, raw = llm.call(WRITER, TEMPLATE_SYS, json.dumps(realize.writer_payload(rep), ensure_ascii=False), f"tpl:{g}:{sig}", temperature=0.7)
        tpls = (out or {}).get("templates") if isinstance(out, dict) else None
        res = {"generator": g, "signature": sig, "draft_seed": rep_seed, "slot_sets": sorted({slotset(p) for _, p in inst}), "templates": []}
        if not isinstance(tpls, list):
            res["error"] = raw[:300]
            return res
        for t in tpls[:K]:
            fails = []
            for s, p in inst[:6]:  # the drafting instance + 5 others
                _, bad = check_template(t, p)
                if bad:
                    fails.append({"seed": s, "fail": bad})
            res["templates"].append({"text": t, "checked_on": [s for s, _ in inst[:6]], "failures": fails, "passes_checks": not fails})
        return res

    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, chosen))
    if only:
        old = json.loads((HERE / "runs" / "templates.json").read_text())
        (HERE / "runs" / "templates.v1_context_slot.json").write_text(json.dumps(old, indent=1, ensure_ascii=False))
        res = [r for r in old["templates"] if r["generator"] not in only] + res
    (HERE / "runs").mkdir(exist_ok=True)
    (HERE / "runs" / "templates.json").write_text(json.dumps({"templates": res, "usage": llm.usage_summary()}, indent=1, ensure_ascii=False))
    measure.log_ai_calls("exp1", "draft_templates", llm.USAGE)
    n = sum(len(r["templates"]) for r in res)
    ok = sum(t["passes_checks"] for r in res for t in r["templates"])
    print(f"{len(res)} signatures, {n} templates drafted, {ok} pass checks on 6 instances each")
    print(json.dumps(llm.usage_summary(), indent=1))


def items():
    by = pool()
    T = json.loads((HERE / "runs" / "templates.json").read_text())["templates"]
    jobs = []
    for r in T:
        good = [t["text"] for t in r["templates"] if t["passes_checks"]]
        inst = by[r["generator"]][r["signature"]][6:9]  # 3 instances not used for drafting or checking
        for j, (s, p) in enumerate(inst):
            jobs.append((r["generator"], r["signature"], s, p, good[j % len(good)] if good else None))

    def one(job):
        g, sig, s, p, tpl = job
        # arm A: per-item wording exactly as v3 (up to 2 rewrites on a surface failure)
        avoid, a_real, attempts, t0 = None, None, 0, time.time()
        for _ in range(3):
            attempts += 1
            pa = p.get("_original", p)
            a_real, raw = realize.write(pa, f"exp1A:{g}:{s}", avoid)
            if not a_real:
                continue
            _, bad = check_template(a_real["template"], pa)
            if not bad:
                break
            avoid, a_real = bad, None
        b_real = check_template(tpl, p)[0] if tpl else None
        return {"generator": g, "signature": sig, "seed": s, "problem": p,
                "A": {"realized": a_real, "attempts": attempts, "seconds": round(time.time() - t0, 1)},
                "B": {"realized": b_real, "template": tpl}}

    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, jobs))
    (HERE / "runs" / "items.json").write_text(json.dumps({"items": res, "usage": llm.usage_summary()}, indent=1, ensure_ascii=False))
    measure.log_ai_calls("exp1", "items_armA", llm.USAGE)
    print(len(res), "problems;", sum(1 for r in res if r["A"]["realized"]), "arm A written;", sum(1 for r in res if r["B"]["realized"]), "arm B filled")
    print(json.dumps(llm.usage_summary(), indent=1))


def retry():
    """One redraft, with the failure reasons, for any signature with fewer than 2 templates passing the checks
    (the same one-retry policy v3 uses for per-item wording)."""
    by = pool()
    d = json.loads((HERE / "runs" / "templates.json").read_text())
    for r in d["templates"]:
        good = [t for t in r["templates"] if t["passes_checks"]]
        if len(good) >= 2:
            continue
        inst = by[r["generator"]][r["signature"]]
        rep = dict(inst)[r["draft_seed"]]
        reasons = sorted({f for t in r["templates"] for x in t["failures"] for f in x["fail"]})
        payload = {**realize.writer_payload(rep, avoid=reasons)}
        out, raw = llm.call(WRITER, TEMPLATE_SYS, json.dumps(payload, ensure_ascii=False), f"tpl_retry:{r['generator']}:{r['signature']}", temperature=0.7)
        for tx in ((out or {}).get("templates") or [])[:K]:
            fails = []
            for s, p in inst[:6]:
                _, bad = check_template(tx, p)
                if bad:
                    fails.append({"seed": s, "fail": bad})
            r["templates"].append({"text": tx, "checked_on": [s for s, _ in inst[:6]], "failures": fails, "passes_checks": not fails, "attempt": 2})
        print(r["signature"], "retry:", [t["passes_checks"] for t in r["templates"] if t.get("attempt") == 2], reasons)
    (HERE / "runs" / "templates.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))
    measure.log_ai_calls("exp1", "draft_templates_retry", llm.USAGE)


def refill():
    """Rebuild arm B (template fill, no model call) from the current templates.json, keeping arm A as generated."""
    by = pool()
    T = {r["signature"]: [t["text"] for t in r["templates"] if t["passes_checks"]] for r in json.loads((HERE / "runs" / "templates.json").read_text())["templates"]}
    data = json.loads((HERE / "runs" / "items.json").read_text())
    for j, d in enumerate(data["items"]):
        p = dict(by[d["generator"]][d["signature"]])[d["seed"]]
        good = T.get(d["signature"], [])
        k = [x["seed"] for x in data["items"] if x["signature"] == d["signature"]].index(d["seed"])
        tpl = good[k % len(good)] if good else None
        d["problem"] = p
        d["B"] = {"realized": check_template(tpl, p)[0] if tpl else None, "template": tpl}
    (HERE / "runs" / "items.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
    print("arm B refilled for", len(data["items"]), "problems")


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "draft":
        draft(set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None)
    else:
        {"items": items, "refill": refill, "retry": retry}[a]()
