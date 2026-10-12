"""Seeded-defect evaluation of the verification stacks (pre-registered in PREREG.md, measure 5).

Known defects are planted in copies of evaluation items that the stack APPROVED in their original form, so a change of
decision is caused by the planted defect. 'Caught' means the stack no longer approves the item without a human
(v3: decision != auto_pass; v2: ready_for_human_review is False).

    python mutate.py v3 runs/eval.json            -> runs/mutations_v3.json
    python mutate.py v2 ../out/UM.v2.rep1.json ../out/UM.v2.rep2.json ../out/UM.v2.rep3.json -> runs/mutations_v2.json

Mutation types:
  key        the key points at a distractor (a wrong key)
  leak       a sentence stating the tested rule is inserted before the question sentence
  number     one given number in the stem is changed by 25% (the key no longer follows)
  dup        one distractor is made identical to the key
  cue        for tuple answers: the distractors become one-component edits of the key (convergence cue);
             otherwise the key alone gets an extra clause (unique-form / length cue)
  convention the stated convention the answer depends on is deleted ('maximum', 'significant figures', 'worst-case')
"""
import copy
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "models"))
import llm  # noqa: E402
import verify  # noqa: E402

LEAK = {  # one canonical rule statement per family (keyed by v3 model and by v2 rule)
    "err_prop": "Remember that the relative errors add, each multiplied by the power of its quantity.",
    "abs_unc": "Remember that in a sum or a difference the absolute errors always add.",
    "sigfig": "A product keeps as many significant figures as its least precise factor, and a sum as many decimal places as its least precise term.",
    "unit_sys": "The numerical value changes as n_2 = n_1 (M_1/M_2)^a (L_1/L_2)^b (T_1/T_2)^c, where a, b, c are the dimensions of the quantity.",
    "dim_power": "Write the dimensions of each quantity in terms of M, L and T, then equate the powers of M, L and T on both sides.",
    "dim_const": "Each added term has the same dimensions as the left-hand side, and the argument of a sine or an exponential is dimensionless.",
    "dim_equiv": "Two quantities have the same dimensions only when their powers of M, L and T all match; for example torque and work are both [M L^2 T^-2].",
}
RULE_FAMILY = {"PHY-UM-10": "err_prop", "PHY-UM-09": "abs_unc", "PHY-UM-05": "sigfig", "PHY-UM-03": "unit_sys", "PHY-UM-16": "dim_power", "PHY-UM-02": "dim_equiv"}
CONVENTION_WORDS = [r"\bmaximum\b", r"\bworst[- ]case\b", r"\bmaximum possible\b", r"with the correct number of significant figures", r"significant figures", r"largest possible"]


def insert_before_question(text, sentence):
    parts = re.split(r"(?<=[.!])\s+", text.strip())
    if len(parts) == 1:
        return sentence + " " + text
    return " ".join(parts[:-1] + [sentence, parts[-1]])


def change_number(text):
    """Scale the first number found inside $...$ by 1.25 (keeping its decimal places)."""
    for m in re.finditer(r"\$[^$]*\$", text):
        seg = m.group(0)
        n = re.search(r"(?<![\w^{])(\d+\.\d+|\d{2,})", seg)
        if n:
            s = n.group(1)
            dec = len(s.split(".")[1]) if "." in s else 0
            new = f"{float(s) * 1.25:.{dec}f}"
            if new == s:
                continue
            seg2 = seg[:n.start()] + new + seg[n.end():]
            return text[:m.start()] + seg2 + text[m.end():]
    return None


def delete_convention(text):
    for pat in CONVENTION_WORDS:
        if re.search(pat, text, re.I):
            t = re.sub(pat, "", text, count=1, flags=re.I)
            return re.sub(r"\s{2,}", " ", t).replace(" ,", ",").replace(" ?", "?")
    return None


def tuple_cue_options(options, key_index):
    nums = [verify.numbers(o) for o in options]
    k = nums[key_index]
    if not all(len(n) == len(k) >= 2 for n in nums):
        return None
    # rebuild distractors as one-component edits of the key, keeping the key's text form
    key_text = options[key_index]
    found = list(re.finditer(r"-?\d+(?:\.\d+)?", key_text))
    if len(found) < 2:
        return None
    out = []
    for j, m in enumerate(found[:3]):
        v = m.group(0)
        bump = str(int(v) + 1) if re.fullmatch(r"-?\d+", v) else f"{float(v) * 1.5:g}"
        out.append(key_text[:m.start()] + bump + key_text[m.end():])
    new = list(options)
    di = [i for i in range(4) if i != key_index]
    for i, t in zip(di, out):
        new[i] = t
    return new if len(set(new)) == 4 else None


def mutations(stem, template, options, key_index, family):
    """Yield (type, stem, template, options, key_index). template is None for v2 items."""
    yield "key", stem, template, options, (key_index + 1) % 4
    if family in LEAK:
        yield ("leak", insert_before_question(stem, LEAK[family]), insert_before_question(template, LEAK[family]) if template else None,
               options, key_index)
    s2 = change_number(stem)
    if s2:
        yield "number", s2, template, options, key_index
    d = list(options); d[(key_index + 1) % 4] = options[key_index]
    yield "dup", stem, template, d, key_index
    tc = tuple_cue_options(options, key_index)
    if tc:
        yield "cue", stem, template, tc, key_index
    else:
        c = list(options); c[key_index] = options[key_index].rstrip() + ", which is the expected result for this situation"
        yield "cue", stem, template, c, key_index
    s3 = delete_convention(stem)
    if s3:
        t3 = delete_convention(template) if template else None
        yield "convention", s3, t3 if t3 else template, options, key_index


# ------------------------------------------------------------------ v3 stack
def v3_decide(item, stem, template, options, key_index, tag):
    p = copy.deepcopy(item["problem"])
    realized = {"template": template, "stem": stem}
    gen = verify.generic_checks(stem, options, key_index)
    rec = verify.record_checks(p, realized)
    if any(s == "fail" for s, _ in rec.values()):
        return {"status": "surface_fail", "fired": [c for c, (s, _) in rec.items() if s == "fail"]}
    ask = verify.ask_roundtrip(stem, p["ask"], p["ask_alternatives"], tag, 0)
    solves = verify.blind_solves(stem, options, key_index, tag)
    from run import SKILL
    crit = verify.critic(stem, options, key_index, SKILL[item["model"]], tag)
    d = verify.decide(gen, rec, ask, solves, crit)
    d["fired"] = d["hard"] + d["cues"] + [f"solver:{m}" for m in d["solver_disagree"]] + [f"critic:{c}" for c in d["critic_flags"]]
    return d


def run_v3(path):
    data = json.loads(Path(path).read_text())
    jobs = []
    for it in data["items"]:
        if it.get("decision", {}).get("status") != "auto_pass":
            continue
        opts = [o["text"] for o in it["problem"]["options"]]
        for mt, s, t, o, k in mutations(it["realized"]["stem"], it["realized"]["template"], opts, it["problem"]["key_index"], it["model"]):
            # a v3 writer cannot change a slot's number; a 'number' defect in v3 can only arrive as a digit typed into
            # the template, so the realistic v3 mutation is applied to the template as well
            if mt == "number":
                t = change_number_template(it, s)
            jobs.append((it, mt, s, t, o, k))

    def one(j):
        it, mt, s, t, o, k = j
        return {"model": it["model"], "seed": it["seed"], "type": mt, "decision": v3_decide(it, s, t, o, k, f"mut:{mt}:{it['model']}:{it['seed']}")}
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, jobs))
    return res


def change_number_template(it, mutated_stem):
    """Represent the number change as the writer typing the changed value instead of using the slot."""
    p = it["problem"]; tpl = it["realized"]["template"]
    for f in p["facts"]:
        if f["tex"] not in mutated_stem and "{" + f["slot"] + "}" in tpl:
            new_tex = next((seg for seg in re.findall(r"\$[^$]*\$", mutated_stem) if seg not in it["realized"]["stem"]), None)
            if new_tex:
                return tpl.replace("{" + f["slot"] + "}", new_tex, 1)
    return tpl


# ------------------------------------------------------------------ v2 stack
def run_v2(paths):
    sys.path.insert(0, str(HERE.parent))
    import v2_run as V
    bank = V.bank_text()
    d1 = json.loads((HERE.parent / "out/v1_baseline/UM.muse.drafts.json").read_text())
    import v1_specs as V1
    prev = {x["rule_id"]: dict(x["draft"], spec=dict(V1.SPEC[x["rule_id"]], kind=V.RULE_KIND[x["rule_id"]])) for x in d1["drafts"]}
    jobs = []
    for path in paths:
        data = json.loads(Path(path).read_text())
        for rid, it in data["items"].items():
            if not it.get("draft") or not it.get("summary", {}).get("ready_for_human_review"):
                continue
            d = it["draft"]
            for mt, s, _, o, k in mutations(d["stem"], None, d["options"], d["correct_index"], RULE_FAMILY.get(rid, "")):
                m = copy.deepcopy(d); m["stem"], m["options"], m["correct_index"] = s, o, k
                jobs.append((Path(path).stem, rid, mt, m))

    def one(j):
        src, rid, mt, m = j
        G = V.det_gates(rid, m, prev[rid], bank)
        J, _ = V.llm_judges(rid, m, prev[rid]["stem"])
        G.update(J)
        S = V.summarize(G)
        fired = S["automated_hard_fail"] + S["llm_fail"]
        return {"source": src, "rule": rid, "type": mt, "approved": S["ready_for_human_review"], "fired": fired, "review_flags": S["review_flags"]}
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, jobs))
    return res


if __name__ == "__main__":
    which = sys.argv[1]
    if which == "v3":
        res = run_v3(sys.argv[2])
        caught = lambda r: r["decision"]["status"] != "auto_pass"
    else:
        res = run_v2(sys.argv[2:])
        caught = lambda r: not r["approved"]
    from collections import defaultdict
    tab = defaultdict(lambda: [0, 0])
    for r in res:
        tab[r["type"]][0] += caught(r); tab[r["type"]][1] += 1
    summary = {t: {"caught": c, "n": n} for t, (c, n) in sorted(tab.items())}
    out = {"stack": which, "summary": summary, "results": res, "usage": llm.usage_summary()}
    name = which if which == "v3" else "v2_" + "_".join(Path(x).stem.split(".")[-1] for x in sys.argv[2:])
    (HERE / "runs" / f"mutations_{name}.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str))
    print(json.dumps(summary, indent=1))
