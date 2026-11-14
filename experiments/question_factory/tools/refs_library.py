"""The owner's reference questions for one chapter, gathered into a private folder outside git.

  python tools/refs_library.py <slug> <subject> "<chapter title as in the Aakash extraction>" [--pyq <sheet.xlsx>]
    -> ~/projects/qf_refs/<subject>/<slug>/   pyq_<tab>.csv (each tab of the owner's chapter PYQ sheet, exported from
                                              Drive as .xlsx: curated anchors, model guide, NEET, JEE Main, JEE Advanced)
                                              aakash.csv (that chapter's rows of the Aakash extraction, ~/phase2_work)
                                              PROFILE.md (what the chapter's real questions look like: forms, length,
                                              numbers; the writer and the map are given it)

These are copyrighted: the factory uses them for coverage, difficulty and exam style only. qf auto copies the folder
into chapters/<slug>/refs/ (git-ignored) before writing.
"""
import csv
import os
import re
import statistics
import sys

LIB = os.environ.get("QF_REFS", os.path.expanduser("~/projects/qf_refs"))
AAKASH = os.environ.get("QF_AAKASH", os.path.expanduser("~/phase2_work/input"))
KEEP = ["canonical_question_id", "section", "question_type", "question_text", "option_1", "option_2", "option_3", "option_4",
        "correct_answer_text", "phase1_question_pattern", "phase1_pattern_description"]


def from_xlsx(path, d):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True)
    out = []
    for ws in wb.worksheets:
        rows = [[("" if c is None else str(c)) for c in r] for r in ws.iter_rows(values_only=True)]
        rows = [r for r in rows if any(x.strip() for x in r)]
        name = re.sub(r"[^a-z0-9]+", "_", ws.title.lower()).strip("_")
        with open(f"{d}/pyq_{name}.csv", "w", newline="") as fh:
            csv.writer(fh).writerows(rows)
        out.append((ws.title, len(rows) - 1))
    return out


def texts(d):
    out = []
    for f in sorted(os.listdir(d)):
        if f.endswith(".csv") and "guide" not in f:
            for r in csv.DictReader(open(os.path.join(d, f), newline="", encoding="utf-8")):
                t = r.get("question_text") or r.get("Question Text") or r.get("Benchmark Question Text") or ""
                if t.strip():
                    opts = [r.get(k, "") for k in ("option_1", "option_2", "option_3", "option_4", "Option A", "Option B", "Option C", "Option D") if r.get(k)]
                    out.append((f, t, [o for o in opts if o and o != "N/A"]))
    return out


def profile(d, title):
    """counts only: what the real questions of this chapter look like, for the writer to match"""
    T = texts(d)
    if not T:
        return
    words = [len(t.split()) for _, t, _ in T]
    num = sum(1 for _, _, o in T if o and all(re.match(r"\s*[-−+]?\(?\d", x) for x in o))
    ar = sum(1 for _, t, _ in T if re.search(r"assertion|reason \(r\)", t, re.I))
    st = sum(1 for _, t, _ in T if re.search(r"statement|(?:^|\s)I\.\s|\bI\b.*\bII\b", t))
    mt = sum(1 for _, t, _ in T if re.search(r"\bmatch\b|column|list[- ]i", t, re.I))
    neg = sum(1 for _, t, _ in T if re.search(r"\b(not|incorrect|false|except)\b", t, re.I))
    integ = sum(1 for _, _, o in T if not o)
    n = len(T)
    pct = lambda k: f"{100 * k / n:.0f} %"
    L = [f"# Exam profile: {title}", "",
         f"From {n} real questions (the owner's PYQ sheet and the Aakash extraction). Counts only; nothing here is copied.", "",
         f"- stem length: median {statistics.median(words):.0f} words (middle half {sorted(words)[n // 4]}-{sorted(words)[3 * n // 4]})",
         f"- options that are numbers (numericals): {pct(num)}",
         f"- integer / answer-only (no options): {pct(integ)}",
         f"- assertion-reason: {pct(ar)}; statement-based (I, II, ...): {pct(st)}; match the columns: {pct(mt)}",
         f"- asked in the negative (NOT / incorrect / except): {pct(neg)}",
         "", "Write the chapter's questions to look like these: similar stem length, the same mix of forms, data given",
         "as exams give it (round values; only the assumptions a real paper would state)."]
    open(os.path.join(d, "PROFILE.md"), "w").write("\n".join(L) + "\n")
    import json
    q = sorted(words)
    json.dump({"title": title, "n": n, "stem_words": {"median": statistics.median(words), "q1": q[n // 4], "q3": q[3 * n // 4]},
               "share": {"numerical": num / n, "integer": integ / n, "assertion_reason": ar / n, "statements": st / n,
                         "match": mt / n, "negative": neg / n}}, open(os.path.join(d, "profile.json"), "w"), indent=1)


def main(slug, subject, title, pyq=None):
    d = os.path.join(LIB, subject, slug)
    os.makedirs(d, exist_ok=True)
    if pyq:
        for t, n in from_xlsx(pyq, d):
            print(f"pyq tab {t}: {n} rows")
    src = os.path.join(AAKASH, f"{subject.upper()}_PHASE1_PATTERNS.csv")
    if os.path.exists(src):
        rows = [r for r in csv.DictReader(open(src, newline="", encoding="utf-8")) if r.get("chapter_title", "").strip().lower() == title.strip().lower()]
        with open(os.path.join(d, "aakash.csv"), "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=KEEP, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print(f"aakash: {len(rows)} rows")
    profile(d, title)
    print(f"library: {d}")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[2], a[a.index("--pyq") + 1] if "--pyq" in a else None)
