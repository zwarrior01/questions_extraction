"""Closeness of each item to every question of a source text (e.g. NCERT Exemplar ch. 2).

    python similarity.py <source.txt>    -> similarity_report.json; exits 1 if any item crosses a threshold

The source text is not stored in the repo. Per item: the closest source question by word 4-gram containment
(share of the item's 4-grams found in that question), by character similarity (difflib), and by shared numbers.
Thresholds: 4-gram containment > 0.15, character ratio > 0.5, or 3+ shared non-trivial numbers.
"""
import difflib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def clean(s):
    s = re.sub(r"\\[a-zA-Z]+|[${}^_\\]", " ", s.lower())
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9. ]", " ", s)).strip()


def grams(s, n=4):
    w = s.split()
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def numbers(s):
    return {x for x in re.findall(r"\d+\.?\d*", s) if x not in {"0", "1", "2", "3", "4", "5", "10", "100"}}


def main(src_path):
    text = open(src_path, encoding="utf-8").read()
    parts = re.split(r"\n(?=2\.\d+\s)", text)
    source = {re.match(r"2\.\d+", p).group(): clean(p) for p in parts if re.match(r"2\.\d+", p)}
    items = json.load(open(os.path.join(HERE, "questions.json")))["items"]
    report, flagged = {}, []
    for q in items:
        mine = clean(q["stem"] + " " + " ".join(q["options"]))
        g = grams(mine)
        best = {}
        for sid, s in source.items():
            cont = len(g & grams(s)) / max(1, len(g))
            ratio = difflib.SequenceMatcher(None, mine, s).ratio()
            shared = sorted(numbers(mine) & numbers(s))
            for k, v in (("gram4", cont), ("chars", ratio), ("numbers", len(shared))):
                if v > best.get(k, (0, None))[0]:
                    best[k] = (v, sid, shared if k == "numbers" else None)
        row = {k: {"value": round(v[0], 3), "closest": v[1], **({"shared": v[2]} if v[2] else {})} for k, v in best.items()}
        hit = row.get("gram4", {}).get("value", 0) > 0.15 or row.get("chars", {}).get("value", 0) > 0.5 \
            or row.get("numbers", {}).get("value", 0) >= 3
        row["flag"] = hit
        flagged += [q["id"]] if hit else []
        report[q["id"]] = row
        print(q["id"], json.dumps(row))
    json.dump({"source_questions": len(source), "flagged": flagged, "items": report},
              open(os.path.join(HERE, "similarity_report.json"), "w"), indent=1)
    print(f"\n{len(source)} source questions; flagged: {flagged or 'none'}")
    sys.exit(1 if flagged else 0)


if __name__ == "__main__":
    main(sys.argv[1])
