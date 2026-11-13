"""Step D1: shuffle each item's options so the key is spread over (1)-(4) (models put the right answer first), keep
the distractor notes and the plan's option labels in step, and re-check the plan in the new order.

  python tools/finalize.py <slug>        -> chapters/<slug>/bank.json  (one list of items, in tree order)
"""
import json
import random
import sys

from common import chapter_dir, dump, load
from generate import check_item, figures


def fixed_order(it):
    """options that must stay where the writer put them: the four standard Assertion-Reason options, and options
    a figure draws and names by number ("(1)" ... "(4)": shuffling would put the wrong option under each drawing)"""
    if it.get("nature") == "assertion_reason" or "Assertion (A)" in it.get("question", ""):
        return True
    fig = json.dumps((it.get("figure") or {}).get("params", {}), ensure_ascii=False) if isinstance(it.get("figure"), dict) else ""
    return all(f"({n})" in fig for n in range(1, 5))

def run(slug):
    d = chapter_dir(slug)
    tree = load(f"{d}/pattern_tree.json")
    bank, rng = [], random.Random(20261113)
    order = [lv["code"] for m in tree["models"] for lv in m["levels"]]
    targets = []
    import glob
    sets = sorted({1} | {int(f.rsplit("-s", 1)[1][:-5]) for f in glob.glob(f"{d}/items/*-s*.json")})
    for k in sets:                                    # set 1 first, so the first questions keep their place
        for code in order:
            lv = load(f"{d}/items/{code if k == 1 else f'{code}-s{k}'}.json")
            for r in (lv or {}).get("items", []):
                if not r.get("item") or r["problems"]:
                    continue
                targets.append(dict(r, set=k, tag=r.get("tag") or (r["variant"] if k == 1 else f"{r['variant']}-s{k}")))
    import hashlib
    import re


    def seed(r):          # per item: an unchanged question keeps its option order (and its blind solve) on every run
        return int(hashlib.md5((r["tag"] + r["item"]["question"] + "|".join(r["item"]["options"])).encode()).hexdigest()[:8], 16)


    keys = [(seed(r) % 4) + 1 for r in targets]
    L = r"\(?[a-d1-4]\)?(?!\d|\.\d)"        # an option's label, never the first digit of a number ("is 3.82 × 10⁸")
    OPTREF = [(re.compile(p, re.I), r) for p, r in [
        (r",?\s*(?:which is|as stated in|as in|given in|i\.e\.)\s+option\s*" + L, ""),     # ", which is option (c)"
        (r"\b(?:the )?correct (?:option|statement|answer|choice) is\s+option\s*" + L + r"\s*:\s*", "the answer: "),
        (r"\b(?:the )?correct (?:option|statement|answer|choice) is\s+option\s*" + L + r"\s*,?\s*", "the answer is "),
        (r"\b(?:the )?correct (?:option|answer|choice) is\s*\([a-d1-4]\)\s*", "the answer is "),
        (r"\b(?:the )?correct (?:option|answer|choice) is\s*" + L + r"(?=\s*(?:[:,]|\.(?!\d)|$))[:,]?\s*", "the answer is "),
        (r"\b(?:the )?correct (?:option|statement) is\b", "the answer is"),
        (r"\boption\s*" + L + r"\s*[:,]?\s*", ""),
    ]]


    def unoption(e):
        for rx, rep in OPTREF:
            e = rx.sub(rep, e)
        e = re.sub(r"[,;]?\s*(?:so |hence,? |thus,? |therefore,? )?(?:the answer is|the answer:)\s*\.?$", ".", e)   # nothing left to say
        e = re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s{2,}", " ", e)).strip()
        if e in (".", "") or re.fullmatch(r"(?:so|hence|thus|therefore)[,.]?", e, re.I):
            return ""
        return e[:1].upper() + e[1:] if e else e
    old_bank = {b.get("tag", b["variant"]): b for b in (load(f"{d}/bank.json") or [])}
    meta = {v["code"]: (m, lv, v) for m in tree["models"] for lv in m["levels"] for v in lv["variants"]}
    for r, k in zip(targets, keys):
        it = json.loads(json.dumps(r["item"]))
        old = it["answer"]
        if fixed_order(it):                                         # kept exactly as written
            perm = {p: p for p in range(1, 5)}
        else:
            others = [i for i in range(1, 5) if i != old]
            random.Random(seed(r)).shuffle(others)
            perm = {k: old}                                         # new position -> old position
            for pos in [p for p in range(1, 5) if p != k]:
                perm[pos] = others.pop()
        k = next(p for p in range(1, 5) if perm[p] == old)
        it["options"] = [r["item"]["options"][perm[p] - 1] for p in range(1, 5)]
        it["answer"] = k
        dist = r["item"].get("distractors") or {}
        it["distractors"] = {str(p): dist.get(str(perm[p]), "") for p in range(1, 5) if p != k}
        if isinstance(it.get("plan"), dict) and it["plan"].get("options"):
            po = {o.get("label"): o for o in it["plan"]["options"]}
            it["plan"]["options"] = [dict(po.get("abcd"[perm[p] - 1], {}), label="abcd"[p - 1]) for p in range(1, 5)]
        it["explanation"] = [x for x in (unoption(e) for e in it.get("explanation", [])) if x]
        m, lv, v = meta[r["variant"]]
        bank.append({"id": f"{slug}-{r['tag']}", "variant": r["variant"], "set": r["set"], "tag": r["tag"], "level": lv["code"], "model": m["code"],
                     "model_name": m["name"], "level_name": lv["name"], "variant_name": v["name"], "role": v["role"],
                     "subtopic_ids": v.get("subtopic_ids", []), "item": it})
    for b in bank:                                                  # carry the blind solve over when nothing changed
        o = old_bank.get(b["tag"])
        if o and o.get("blind") and o["item"]["question"] == b["item"]["question"] and o["item"]["options"] == b["item"]["options"]:
            b["blind"] = o["blind"]
    verdict = figures({b["id"]: b["item"] for b in bank})
    bad = 0
    for b in bank:
        P, solved = check_item(b["item"], b["id"], verdict)
        b["checks"] = {"problems": P, "solved": solved}
        bad += bool(P)
    dump(f"{d}/bank.json", bank)
    import collections
    print(len(bank), "items;", bad, "fail after shuffling; key positions:", dict(collections.Counter(b["item"]["answer"] for b in bank)))
    return bank


if __name__ == "__main__":
    run(sys.argv[1])
