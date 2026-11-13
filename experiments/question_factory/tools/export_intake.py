"""Step E (part 2): what intake.py needs to load the chapter, and what the reviewer needs to check it.

  python tools/export_intake.py <slug>   (run by `qf.sh export` after export.py)
    -> export/patterns.csv          the pattern tab (intake.py patterns): models > levels > variants of this chapter
       export/solutions/<id>.json   each question's worked solution (schema 3.2, checked by the page's own checks)
       export/fingerprints.json     a hash of each question as exported: the loader refuses rows changed after it
       export/REVIEW_PACK.md        how to review the export in a fresh ChatGPT chat
"""
import csv
import hashlib
import json
import os
import sys

from common import chapter_dir, dump, load
import solution32

PCOLS = ["class", "subject", "chapter", "chapter_id", "code", "kind", "parent", "name", "description", "common_mistakes", "status",
         "replaced_by", "pattern_id"]


def fingerprint(question, options, answer):
    return hashlib.sha256(json.dumps([question.strip(), [o.strip() for o in options], int(answer)], ensure_ascii=False).encode()).hexdigest()[:16]


def main(slug):
    d = chapter_dir(slug)
    out = os.path.join(d, "export")
    bank, tree, ch = load(f"{d}/bank.json"), load(f"{d}/pattern_tree.json"), load(f"{d}/chapter.json")
    subs = {s["id"]: s["name"] for t in ch["topics"] for s in t["subtopics"]}
    base = {"class": ch.get("class", ""), "subject": ch["subject"], "chapter": ch["chapter"], "chapter_id": ch["chapter_id"],
            "status": "active", "replaced_by": "", "pattern_id": ""}
    with open(os.path.join(out, "patterns.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=PCOLS)
        w.writeheader()
        for m in tree["models"]:
            w.writerow(dict(base, code=m["code"], kind="model", parent="", name=m["name"], description=m.get("description", ""), common_mistakes=""))
            for lv in m["levels"]:
                w.writerow(dict(base, code=lv["code"], kind="level", parent=m["code"], name=lv["name"], description=lv.get("description", ""), common_mistakes=""))
                for v in lv["variants"]:
                    w.writerow(dict(base, code=v["code"], kind="variant", parent=lv["code"], name=v["name"], description=v.get("form", ""),
                                    common_mistakes="\n".join(v.get("common_mistakes", []))))
    os.makedirs(os.path.join(out, "solutions"), exist_ok=True)
    old_prints = load(os.path.join(out, "fingerprints.json"), {})
    ver = os.path.join(out, "questions.verified.csv")
    old_ok = {r["id"] for r in csv.DictReader(open(ver, newline="", encoding="utf-8-sig"))   # "ok", and the row as exported
              if (r.get("verdict") or "").strip().lower() == "ok" and old_prints.get(r["id"]) ==
              fingerprint(r["question"], [r.get(f"option_{i}", "") for i in range(1, 5)], r["answer"])} if os.path.exists(ver) else set()
    prints, bad = {}, []
    for b in bank:
        it = b["item"]
        meta = {"subject": ch["subject"], "chapter": ch["chapter"], "subtopic": subs.get((b["subtopic_ids"] or [""])[0], ""),
                "class": ch.get("class", ""), "variant_name": b["variant_name"]}
        sp = solution32.spec(it, meta)
        sp["source"] = {"factory_id": b["id"], "variant": b["variant"], "role": b["role"]}
        P = solution32.check(sp)
        if P:
            bad.append((b["variant"], P[:2]))
        dump(os.path.join(out, "solutions", b["id"] + ".json"), sp)
        prints[b["id"]] = fingerprint(it["question"], it["options"], it["answer"])
    dump(os.path.join(out, "fingerprints.json"), prints)
    # a question reviewed "ok" before and unchanged since keeps its verdict: the reviewer sees only what is new
    if old_ok:
        qp = os.path.join(out, "questions.csv")
        rows = list(csv.DictReader(open(qp, newline="", encoding="utf-8")))
        kept = 0
        for r in rows:
            if r["id"] in old_ok and old_prints.get(r["id"]) == prints.get(r["id"]):
                r["verdict"], r["feedback"] = "ok", "(reviewed in an earlier round, unchanged)"
                kept += 1
        with open(qp, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        print(f"{kept} rows keep their earlier 'ok'; {len(rows) - kept} need review")
    open(os.path.join(out, "REVIEW_PACK.md"), "w").write(REVIEW.format(chapter=ch["chapter"], subject=ch["subject"], n=len(bank), slug=slug))
    print(f"patterns.csv, {len(bank)} solutions ({len(bad)} do not build{': ' + str(bad) if bad else ''}), fingerprints, REVIEW_PACK.md")


REVIEW = """# Review pack: {subject}, {chapter} ({n} questions)

Paste this whole file into a NEW ChatGPT chat, then upload `questions.csv` and the images in `figs/` (each image is
named after the question's `variant` column; `figure_png` names it).

## Your job
You are a senior {subject} teacher checking practice MCQs before students see them. For EVERY row of
`questions.csv`, check:

1. The question is correct, complete and unambiguous; every number it needs is given; the physics/chemistry is
   right for Class 11-12 (CBSE, JEE Main, NEET).
2. Exactly one option is correct, and it is the one in `answer` (1-4). Work it out yourself first.
3. The wrong options are wrong for a real reason (`wrong_options` says which mistake gives each).
4. The `explanation` is correct and leads to the answer.
5. The figure (`figs/<variant>.png`, if `figure_png` is filled) shows the question's situation, does not show the
   answer, and is readable.
6. It is not copied from a book or a coaching site, and it fits the `pattern` described in `variant_name`.

## Fill these three columns, nothing else
- `verdict`: `ok` (no change needed), `fix` (something is wrong) or `drop` (not worth fixing).
- `feedback`: for `fix` or `drop`, exactly what is wrong and how to fix it (the factory rewrites and re-checks
  the question; do not edit the question cells yourself).
- `figure_feedback`: only if the figure is wrong or unclear: what to change.

Return the whole CSV with these columns filled (same rows, same order, all other cells unchanged), as a file
named `questions.verified.csv`, plus a short summary: how many ok / fix / drop, and the most common problems.

## Afterwards (the owner)
Put `questions.verified.csv` in `experiments/question_factory/chapters/{slug}/export/` and commit it.
- Rows marked `fix`: give the file to Codex with "Fix the reviewed rows of {slug}" (CODEX_FACTORY.md, step 9).
- When every kept row is `ok`: `./qf.sh load {slug} --batch <name> --prefix ABCD` (a dry run), then `--commit`.
"""


if __name__ == "__main__":
    main(sys.argv[1])
