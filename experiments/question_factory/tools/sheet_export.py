"""The owner's review sheet for a chapter: one row per question, with an Accept column the owner fills (yes / no).
Uploaded to Drive (Claude/Question factory/<Subject>/<Chapter>/) as a Google Sheet; on the owner's word the sheet is
exported back as CSV and loaded with `./qf.sh load <slug> --batch ... --prefix ... --accept <that.csv> --commit`.

  python tools/sheet_export.py <chapter folder> [--sets 1,2]   -> <chapter>/export/review_sheet.csv
"""
import csv
import json
import os
import sys

COLS = ["Accept", "ID", "Set", "Variant", "Pattern", "Question", "Option 1", "Option 2", "Option 3", "Option 4", "Answer",
        "Figure", "Blind solve", "Gemini review", "Review note", "Realism (1-5)", "Exam fit", "Benchmark note"]


def main(d, sets=None):
    ex = os.path.join(d, "export")
    ver = {r["id"]: r for r in csv.DictReader(open(os.path.join(ex, "questions.verified.csv"), newline="", encoding="utf-8"))} \
        if os.path.exists(os.path.join(ex, "questions.verified.csv")) else {}
    bench = {}
    bp = os.path.join(d, "auto", "benchmark.json")
    if os.path.exists(bp):
        bench = {r["id"]: r for r in json.load(open(bp)).get("judge", [])}
    out = []
    for r in csv.DictReader(open(os.path.join(ex, "questions.csv"), newline="", encoding="utf-8")):
        k = int(r.get("set") or 1)
        if sets and k not in sets:
            continue
        v = ver.get(r["id"], r)
        t = r.get("tag") or r["variant"]
        b = bench.get(t, {})
        out.append({"Accept": "", "ID": r["id"], "Set": k, "Variant": t, "Pattern": r.get("variant_name", ""),
                    "Question": r["question"], **{f"Option {i}": r[f"option_{i}"] for i in range(1, 5)}, "Answer": r["answer"],
                    "Figure": (r.get("figure_tool") or "").split(" ")[0], "Blind solve": "agrees" if "agrees" in (r.get("blind_solve") or "") else r.get("blind_solve", ""),
                    "Gemini review": v.get("verdict", ""), "Review note": (v.get("feedback") or "")[:300],
                    "Realism (1-5)": b.get("realism", ""), "Exam fit": b.get("exam_fit", ""), "Benchmark note": (b.get("note") or "")[:200]})
    p = os.path.join(ex, "review_sheet.csv")
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    print(f"{p}: {len(out)} rows")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], {int(x) for x in a[a.index("--sets") + 1].split(",")} if "--sets" in a else None)
