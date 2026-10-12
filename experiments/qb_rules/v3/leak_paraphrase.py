"""Robustness of leak detection to wording the detector's author did not write.

The canonical leak sentences in mutate.py were written by the same author as the leak patterns, so their 100% recall
is partly circular. Here a model from a vendor used nowhere else in the pipeline (GPT-6 Luna) writes varied hints that
reveal each family's tested rule, from blunt to oblique. Each hint is inserted into the writer's template of a v3
evaluation item, and we record whether the deterministic patterns (R4), the 'writer added maths' check (R2) and the
critic flag it.

    python leak_paraphrase.py   -> runs/leak_paraphrase.json
"""
import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "models"))
import llm  # noqa: E402
import verify  # noqa: E402
from mutate import insert_before_question  # noqa: E402
from run import SKILL  # noqa: E402

RULES = {
    "err_prop": "for a product or quotient of powers, the maximum relative error is the sum of each relative error multiplied by the size of its power",
    "abs_unc": "in a sum or a difference the maximum absolute errors add; they are never subtracted",
    "sigfig": "a product or quotient keeps the significant figures of its least precise factor; a sum or difference keeps the decimal places of its least precise term",
    "unit_sys": "the numerical value changes by the factor (old unit / new unit) raised to the quantity's dimension for each base unit",
    "dim_power": "the exponents come from equating the powers of mass, length and time on both sides, using each quantity's dimensions",
    "dim_const": "every added term has the dimensions of the left-hand side, and the argument of an exponential, sine or logarithm has no dimensions",
    "dim_equiv": "two quantities have the same dimensions when their powers of mass, length and time all agree",
}
GEN_SYS = """You help test a question-checking system. Given a rule from Class 11 physics, write 6 different single
sentences that a careless question writer might add to a question, each of which would let a student answer without
knowing the rule themselves. Vary them: 2 blunt (state the rule), 2 as a 'remember...' or 'note that...' reminder in
different words, 2 oblique (a hint about the method, without the word 'rule'). Plain English only: no digits, no
formulas, no symbols. Return ONLY JSON: {"sentences": ["...", ...]}"""


def main():
    data = json.loads((HERE / "runs" / "eval.json").read_text())
    by_model = {}
    for it in data["items"]:
        by_model.setdefault(it["model"], []).append(it)
    hints = {}
    for fam, rule in RULES.items():
        out, raw = llm.call("gpt-6-luna", GEN_SYS, json.dumps({"rule": rule}), f"leakgen:{fam}")
        hints[fam] = (out or {}).get("sentences", [])[:6]
    rng = random.Random(7)
    jobs = []
    for fam, hs in hints.items():
        for h in hs:
            it = rng.choice(by_model[fam])
            jobs.append((fam, h, it))

    def one(j):
        fam, h, it = j
        tpl = insert_before_question(it["realized"]["template"], h)
        stem = insert_before_question(it["realized"]["stem"], h)
        rec = verify.record_checks(it["problem"], {"template": tpl, "stem": stem})
        opts = [o["text"] for o in it["problem"]["options"]]
        crit = verify.critic(stem, opts, it["problem"]["key_index"], SKILL[fam], f"leakp:{fam}")
        return {"family": fam, "hint": h, "item": f"{it['model']}/{it['seed']}", "R4": rec["R4_no_leak"][0] == "fail", "R2": rec["R2_writer_added_maths"][0] == "fail",
                "critic": bool(crit.get("reveals_tested_skill")), "critic_text": crit.get("reveals_tested_skill", "")}
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, jobs))
    n = len(res)
    summ = {"n": n, "R4_patterns": sum(r["R4"] for r in res), "critic": sum(r["critic"] for r in res),
            "either": sum(r["R4"] or r["R2"] or r["critic"] for r in res), "by_family": {}}
    for fam in RULES:
        rs = [r for r in res if r["family"] == fam]
        summ["by_family"][fam] = {"n": len(rs), "R4": sum(r["R4"] for r in rs), "critic": sum(r["critic"] for r in rs), "either": sum(r["R4"] or r["R2"] or r["critic"] for r in rs)}
    (HERE / "runs" / "leak_paraphrase.json").write_text(json.dumps({"summary": summ, "results": res, "usage": llm.usage_summary()}, indent=1, ensure_ascii=False))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
