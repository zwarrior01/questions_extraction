"""Turn results.json (+ adjudication and solution checks) into the report's tables.

    python build_tables.py <bench-dir>

Writes question_scores.csv (one row per question, both reviewers), TABLES.md (aggregate and controlled tables,
flag lists) and adjudication.json / solutions_check.json copies next to this script.
"""
import csv
import json
import os
import shutil
import statistics as st
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CRIT = [f"C{i}" for i in range(1, 11)]
NAMES = {"C1": "Conceptual depth", "C2": "Reasoning", "C3": "Difficulty", "C4": "Solving steps", "C5": "Novelty",
         "C6": "Distractors", "C7": "Correctness", "C8": "Exam authenticity", "C9": "Relevance", "C10": "Diagnostic value"}
GROUPS = ["original", "JEE Main", "JEE Advanced", "NEET"]


def m(xs):
    xs = [x for x in xs if x is not None]
    return round(st.mean(xs), 2) if xs else None


def main():
    bench = sys.argv[1]
    res = json.load(open(os.path.join(HERE, "results.json")))
    adj = {}
    p = os.path.join(bench, "reviews", "adjudication.json")
    if os.path.exists(p):
        adj = {a["bid"]: a for a in json.load(open(p))}
        shutil.copy(p, os.path.join(HERE, "adjudication.json"))
    sol = {}
    p = os.path.join(bench, "reviews", "solutions_check.json")
    if os.path.exists(p):
        sol = {s["id"]: s for s in json.load(open(p))}
        shutil.copy(p, os.path.join(HERE, "solutions_check.json"))
    qs = res["questions"]
    by_src = {q["src_id"]: q for q in qs}

    # per-question CSV
    with open(os.path.join(HERE, "question_scores.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["blind_id", "source_id", "group", "topic", "type", "answer_status", "quality_mean", "est_difficulty",
                    *[f"{c}_mean" for c in CRIT], *[f"{c}_A" for c in CRIT], *[f"{c}_B" for c in CRIT],
                    "category_A", "category_B", "fit_jee_main_A", "fit_jee_adv_A", "fit_neet_A",
                    "fit_jee_main_B", "fit_jee_adv_B", "fit_neet_B", "answer_ok_A", "answer_ok_B",
                    "issues_A", "issues_B", "adjudication", "solution_check"])
        for q in sorted(qs, key=lambda q: (GROUPS.index(q["group"]), q["topic"] or "", q["src_id"])):
            A, B = q["reviews"].get("A", {}), q["reviews"].get("B", {})
            iss = lambda r: " | ".join(f"{i.get('type')}: {i.get('detail')}" for i in r.get("issues", []) if isinstance(i, dict))
            a = adj.get(q["bid"])
            s = sol.get(q["src_id"])
            w.writerow([q["bid"], q["src_id"], q["group"], q["topic"], q["type"], q["answer_status"], q["quality"],
                        q["est_difficulty"], *[q["mean"][c] for c in CRIT],
                        *[A.get("scores", {}).get(c) for c in CRIT], *[B.get("scores", {}).get(c) for c in CRIT],
                        A.get("category"), B.get("category"),
                        *[(A.get("exam_fit") or {}).get(k) for k in ("jee_main", "jee_advanced", "neet")],
                        *[(B.get("exam_fit") or {}).get(k) for k in ("jee_main", "jee_advanced", "neet")],
                        A.get("answer_ok"), B.get("answer_ok"), iss(A), iss(B),
                        f"{a['answer_verdict']} / {a['question_verdict']}: {a.get('recommended_fix') or ''}" if a else "",
                        f"{s['verdict']}: {'; '.join(s.get('problems', []))}" if s else ""])

    L = []
    bg = res["by_group"]
    L += ["## Aggregate scores by group (mean of two reviewers; 1-5)", "",
          "| Criterion | Originals | JEE Main | JEE Advanced | NEET | All PYQ |", "|---|---|---|---|---|---|"]
    for c in CRIT + ["quality", "est_difficulty"]:
        name = {**NAMES, "quality": "**Quality composite**", "est_difficulty": "Estimated difficulty"}[c]
        L.append(f"| {name} | " + " | ".join(f"{bg[g][c]['mean']} (±{bg[g][c]['sd']})" for g in GROUPS + ["all PYQ"]) + " |")
    L.append("| n | " + " | ".join(str(bg[g]["n"]) for g in GROUPS + ["all PYQ"]) + " |")
    L += ["", "Quality composite = mean of C1, C2, C5, C6, C7, C8, C10 (difficulty, steps and relevance are reported "
          "separately). ± is the standard deviation across questions.", ""]

    L += ["## Difficulty distribution (estimated difficulty, mean of two reviewers, rounded)", "",
          "| Group | 1 | 2 | 3 | 4 | 5 |", "|---|---|---|---|---|---|"]
    for g in GROUPS:
        h = bg[g]["difficulty_hist"]
        L.append(f"| {g} | " + " | ".join(str(h.get(str(k), h.get(k, 0))) for k in range(1, 6)) + " |")
    L += ["", "## Category (reviewer labels, both reviewers counted)", "",
          "| Group | routine | application | multiconceptual | challenging |", "|---|---|---|---|---|"]
    for g in GROUPS:
        c = bg[g]["category"]
        L.append(f"| {g} | " + " | ".join(str(c.get(k, 0)) for k in ("routine", "application", "multiconceptual", "challenging")) + " |")
    L += ["", "## Target-exam fit (reviewer labels, both reviewers counted; share that 'fits')", "",
          "| Group | fits JEE Main | fits JEE Advanced | fits NEET |", "|---|---|---|---|"]
    for g in GROUPS:
        fit = bg[g]["exam_fit"]
        cell = lambda e: f"{fit.get(e, {}).get('fits', 0)}/{sum(fit.get(e, {}).values())}"
        L.append(f"| {g} | {cell('jee_main')} | {cell('jee_advanced')} | {cell('neet')} |")

    L += ["", "## Controlled comparison: same topic and broad type", "",
          "Cells show n, quality composite, estimated difficulty. Small cells (n < 3) are indicative only.", "",
          "| Topic / type | Originals | JEE Main | JEE Advanced | NEET |", "|---|---|---|---|---|"]
    for k, v in res["controlled"].items():
        cell = lambda g: f"{v[g]['n']}: Q {v[g]['quality']}, D {v[g]['difficulty']}" if g in v else "-"
        L.append(f"| {k} | " + " | ".join(cell(g) for g in GROUPS) + " |")

    L += ["", "## Agreement between the two reviewers", "",
          "| Criterion | mean abs. difference | within 1 point | weighted kappa | mean A | mean B |", "|---|---|---|---|---|---|"]
    for c, v in res["agreement"].items():
        L.append(f"| {NAMES.get(c, c)} | {v['mean_abs_diff']} | {v['within_1']} | {v['weighted_kappa']} | {v['mean_A']} | {v['mean_B']} |")
    L += ["", "## Blinding check (origin guesses)", "", "| Reviewer | decided | correct | originals called past exam | PYQ called generated | unsure |", "|---|---|---|---|---|---|"]
    for k, v in res["blinding"].items():
        L.append(f"| {k} | {v['decided']} | {v['correct']} | {v['originals_called_past_exam']} | {v['pyq_called_generated']} | {v['unsure']} |")

    # issues per group
    L += ["", "## Issues raised by reviewers (count across both reviewers; per question in brackets)", "",
          "| Issue | Originals (80) | JEE Main (16) | JEE Advanced (43) | NEET (27) |", "|---|---|---|---|---|"]
    cnt = defaultdict(Counter)
    for q in qs:
        for r in q["reviews"].values():
            for i in r["issues"]:
                if isinstance(i, dict):
                    cnt[i.get("type")][q["group"]] += 1
    for t in ("ambiguity", "shortcut", "weak_distractor", "flawed_wording", "incorrect_or_unsolvable", "out_of_syllabus", "other"):
        L.append(f"| {t} | " + " | ".join(f"{cnt[t][g]} ({round(cnt[t][g] / bg[g]['n'], 2)})" for g in GROUPS) + " |")

    # originals vs comparable PYQ
    pyq_by_topic = defaultdict(list)
    for q in qs:
        if q["group"] != "original":
            pyq_by_topic[q["topic"]].append(q)
    L += ["", "## Originals against comparable PYQs (same topic)", "",
          "An original 'meets JEE Main / NEET standard' if its quality composite and difficulty both reach the median of "
          "that exam's PYQs in the same topic (all-topic median if the topic has fewer than 3). 'Meets JEE Advanced' uses "
          "the JEE Advanced medians.", ""]
    med = {}
    for g in GROUPS[1:]:
        allg = [q for q in qs if q["group"] == g]
        for t in {q["topic"] for q in qs}:
            pool = [q for q in allg if q["topic"] == t]
            pool = pool if len(pool) >= 3 else allg
            med[(g, t)] = (st.median([q["quality"] for q in pool]), st.median([q["est_difficulty"] for q in pool]))
    meets = {g: [] for g in GROUPS[1:]}
    for q in qs:
        if q["group"] != "original":
            continue
        for g in GROUPS[1:]:
            mq, md = med[(g, q["topic"])] if q["topic"] else med[(g, "T7")]
            if q["quality"] >= mq and q["est_difficulty"] >= md:
                meets[g].append(q["src_id"])
    for g, v in meets.items():
        L.append(f"- **{g}**: {len(v)} of 80 ({', '.join(sorted(v))})")
    res["meets"] = meets
    json.dump(res, open(os.path.join(HERE, "results.json"), "w"), indent=1, ensure_ascii=False)
    open(os.path.join(HERE, "TABLES.md"), "w").write("\n".join(L) + "\n")
    # question-by-question markdown
    Q = ["# Question-by-question scores", "", "Mean of the two blind reviewers (A: Claude Opus, B: Claude Sonnet). Q = quality "
         "composite, D = estimated difficulty, C1-C10 as in RUBRIC.md, fit = reviewer A / B labels for JEE Main, JEE Advanced, "
         "NEET (f = fits, e = too easy, h = too hard, o = off pattern). Full evidence text per criterion is in results.json; "
         "both reviewers' raw scores in question_scores.csv.", "",
         "| Source | Group | Topic | Type | Q | D | C1 | C2 | C3 | C4 | C5 | C6 | C7 | C8 | C9 | C10 | Category (A/B) | Fit A | Fit B | Answers | Notes |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    ab = {"fits": "f", "too_easy": "e", "too_hard": "h", "off_pattern": "o"}
    for q in sorted(qs, key=lambda q: (GROUPS.index(q["group"]), q["topic"] or "", q["src_id"])):
        A, B = q["reviews"].get("A", {}), q["reviews"].get("B", {})
        fit = lambda r: "".join(ab.get((r.get("exam_fit") or {}).get(k), "?") for k in ("jee_main", "jee_advanced", "neet"))
        ans = "ok" if q["both_answers_ok"] else "A " + ("ok" if A.get("answer_ok") else "x") + ", B " + ("ok" if B.get("answer_ok") else "x")
        notes = []
        a = adj.get(q["bid"])
        if a and (a["answer_verdict"] != "key_correct" or a["question_verdict"] != "sound"):
            notes.append(f"adjudicated: {a['answer_verdict']}, {a['question_verdict']}")
        s = sol.get(q["src_id"])
        if s and s["verdict"] != "correct":
            notes.append(f"solution: {s['verdict']}")
        cell = lambda c: "" if q["mean"][c] is None else f"{q['mean'][c]:g}"
        Q.append(f"| {q['src_id']} | {q['group']} | {q['topic'] or '-'} | {q['type']} | {q['quality']} | {q['est_difficulty']} | "
                 + " | ".join(cell(c) for c in CRIT) + f" | {A.get('category', '')[:5]}/{B.get('category', '')[:5]} | {fit(A)} | {fit(B)} | {ans} | {'; '.join(notes)} |")
    open(os.path.join(HERE, "QUESTION_SCORES.md"), "w").write("\n".join(Q) + "\n")
    print("\n".join(L[-6:]))


if __name__ == "__main__":
    main()
