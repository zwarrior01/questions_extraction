"""Step B: the chapter's pattern map (model > level > variant) BEFORE any question is written.

Inputs: digest.json (syllabus + the owner's grouping, structure only) and refs/ (reference questions found on the
internet; private). Luna writes the tree; code checks coverage: every subtopic has a variant (or a stated reason),
every owner variation is kept, every reference question is placed in a variant, codes and roles are consistent.

  python tools/pattern_map.py <slug> [--effort high]     -> chapters/<slug>/pattern_tree.json + coverage.json
"""
import json
import os
import sys

from common import ask_json, chapter_dir, dump, load

SYSTEM = r"""You plan the practice question bank of ONE textbook chapter for Indian students (Class 11-12, CBSE + JEE Main + NEET).
You group every kind of question the chapter is examined with into a tree, so that a student who solves a few
questions per group has met every kind of question:

  model (A, B, ...)        a big idea of the chapter, e.g. "Young's modulus: stress, strain and extension"
  level (A1, A2, ...)      one skill inside the model, e.g. "Ratio and scaling of extension"
  variant (A1.1, A1.2 ...) one concrete form of question for that skill, e.g. "same material, radius doubled and
                           length halved: ratio of extensions"

Rules
- Use ALL inputs: the syllabus (every subtopic must be covered by at least one variant, or listed in
  "uncovered_subtopics" with the reason, e.g. "historical note, no exam question"), the owner's existing grouping
  (keep every one of the owner's variations: it becomes a level, or a variant if it is narrow; say which in
  "owner_code"), and the reference questions (place EVERY reference question in exactly one variant; a reference
  question that fits no variant means a variant is missing: add it).
- Variants are written for multiple-choice questions (one correct option out of four). Allowed natures:
  numerical, concept, graph, figure, statements (which statements are true), assertion_reason, match.
- Each level has exactly ONE anchor variant (role "anchor": the one every student must solve, typical difficulty
  for that skill). Other variants: role "practice" (solve if the anchor felt hard), "read" (concept/graph facts:
  reading the solution is enough), "challenge" (harder twist, optional).
- difficulty 1-5: 1 direct recall or one-formula plug-in, 3 typical JEE Main / NEET, 5 JEE Advanced level. A chapter
  needs a spread: some 4-5 where the references show them (combined effects, thermal stress, energy + heat ...).
- Name what makes the variant distinct in "form" (what is given, what is asked, the twist). Do not copy any
  reference question's wording or numbers: describe the form only.
- "figure": true when the question needs a drawing or graph to be posed (a stress-strain curve, wires joined, a
  hanging rod), with "figure_idea" saying what is drawn.
- Keep the tree tight: typically 4-7 models, 2-5 levels per model, 1-4 variants per level, 35-60 variants in all.

Answer with ONE JSON object:
{"models": [{"code": "A", "name": "...", "description": "...",
  "levels": [{"code": "A1", "name": "...", "description": "...", "owner_code": "CH09-V1.2" or null,
    "variants": [{"code": "A1.1", "name": "...", "form": "...", "nature": "numerical", "difficulty": 2,
                  "role": "anchor", "subtopic_ids": ["..."], "chunk_ids": ["..."], "formulas": ["Y = FL/(A dL)"],
                  "common_mistakes": ["..."], "figure": false, "figure_idea": null, "owner_code": null,
                  "refs": ["jee:Q2", "neet:2018-1"]}]}]}],
 "reference_map": [{"ref": "jee:Q1", "variant": "B2.1", "note": "short reason"}],
 "uncovered_subtopics": [{"subtopic_id": "...", "reason": "..."}]}
Reference ids: <source label>:<the number the source gives the question> (e.g. jee:Q3, exemplar:9.12,
neet:<year>-<n>). List every reference question exactly once in reference_map."""


def build_user(dg, refs_dir):
    parts = [f"Chapter: {dg['chapter']} ({dg['subject']})", "", "## Syllabus (topics, subtopics with their textbook chunks)",
             json.dumps(dg["syllabus"], ensure_ascii=False), "", "## The owner's existing grouping (structure only)",
             json.dumps(dg["owner_grouping"], ensure_ascii=False), "", "## Reference questions found on the internet"]
    for s in load(os.path.join(refs_dir, "sources.json"), []):
        if s["file"]:
            parts += ["", f"### source label '{s['label']}': {s['what']}", open(os.path.join(refs_dir, s["file"])).read()]
    return "\n".join(parts)


def fix_ids(tree, dg):
    """models miscopy long ids by a character or two: put back the real id when exactly one real id is that close"""
    real = [s["subtopic_id"] for t in dg["syllabus"] for s in t["subtopics"]] + \
           [c["chunk_id"] for t in dg["syllabus"] for s in t["subtopics"] for c in s["chunks"]] + \
           [c["chunk_id"] for t in dg["syllabus"] for c in t["topic_chunks"]]
    known, fixed = set(real), []

    def near(x):
        c = [r for r in real if len(r) == len(x) and sum(a != b for a, b in zip(r, x)) <= 2]
        return c[0] if len(c) == 1 else None
    for v in (v for m in tree.get("models", []) for lv in m.get("levels", []) for v in lv.get("variants", [])):
        for key in ("subtopic_ids", "chunk_ids"):
            out = []
            for x in v.get(key, []):
                y = x if x in known else near(x)
                if y and y != x:
                    fixed.append(f"{v['code']}: {x} -> {y}")
                out.append(y or x)
            v[key] = out
    for u in tree.get("uncovered_subtopics", []):
        y = u["subtopic_id"] if u["subtopic_id"] in known else near(u["subtopic_id"])
        u["subtopic_id"] = y or u["subtopic_id"]
    return fixed


def check(tree, dg):
    """coverage and consistency -> list of problems (empty = good)"""
    P = []
    subs = {s["subtopic_id"]: s["name"] for t in dg["syllabus"] for s in t["subtopics"]}
    chunk_ids = {c["chunk_id"] for t in dg["syllabus"] for s in t["subtopics"] for c in s["chunks"]} | \
                {c["chunk_id"] for t in dg["syllabus"] for c in t["topic_chunks"]}
    owner = {v["code"] for m in (dg["owner_grouping"] or []) for v in m["variations"]}
    covered, owner_kept, codes, nvar = set(), set(), set(), 0
    for m in tree.get("models", []):
        for lv in m.get("levels", []):
            if not lv["code"].startswith(m["code"]):
                P.append(f"level {lv['code']} is not under model {m['code']}")
            if lv.get("owner_code"):
                owner_kept.add(lv["owner_code"])
            anchors = [v for v in lv.get("variants", []) if v.get("role") == "anchor"]
            if len(anchors) != 1:
                P.append(f"level {lv['code']} has {len(anchors)} anchor variants (needs exactly 1)")
            for v in lv.get("variants", []):
                nvar += 1
                if v["code"] in codes:
                    P.append(f"variant code {v['code']} used twice")
                codes.add(v["code"])
                if not v["code"].startswith(lv["code"] + "."):
                    P.append(f"variant {v['code']} is not under level {lv['code']}")
                if v.get("nature") not in ("numerical", "concept", "graph", "figure", "statements", "assertion_reason", "match"):
                    P.append(f"variant {v['code']}: nature '{v.get('nature')}'")
                if v.get("role") not in ("anchor", "practice", "read", "challenge"):
                    P.append(f"variant {v['code']}: role '{v.get('role')}'")
                if not isinstance(v.get("difficulty"), int) or not 1 <= v["difficulty"] <= 5:
                    P.append(f"variant {v['code']}: difficulty '{v.get('difficulty')}'")
                bad = [s for s in v.get("subtopic_ids", []) if s not in subs]
                if bad:
                    P.append(f"variant {v['code']}: unknown subtopic ids {bad}")
                if not v.get("subtopic_ids"):
                    P.append(f"variant {v['code']}: no subtopic")
                badc = [c for c in v.get("chunk_ids", []) if c not in chunk_ids]
                if badc:
                    P.append(f"variant {v['code']}: unknown chunk ids {badc[:3]}")
                covered.update(v.get("subtopic_ids", []))
                if v.get("owner_code"):
                    owner_kept.add(v["owner_code"])
    excused = {u["subtopic_id"] for u in tree.get("uncovered_subtopics", [])}
    for sid, name in subs.items():
        if sid not in covered and sid not in excused:
            P.append(f"subtopic not covered and not excused: {name}")
    for o in sorted(owner - owner_kept):
        P.append(f"owner variation {o} is not kept (no level or variant has owner_code {o})")
    mapped = [r["variant"] for r in tree.get("reference_map", [])]
    for r in tree.get("reference_map", []):
        if r["variant"] not in codes:
            P.append(f"reference {r['ref']} is placed in unknown variant {r['variant']}")
    return P, {"models": len(tree.get("models", [])), "levels": sum(len(m.get("levels", [])) for m in tree.get("models", [])),
               "variants": nvar, "subtopics_covered": len(covered & set(subs)), "subtopics": len(subs),
               "excused": len(excused), "owner_kept": len(owner & owner_kept), "owner": len(owner),
               "references_mapped": len(mapped)}


if __name__ == "__main__":
    slug = sys.argv[1]
    effort = sys.argv[sys.argv.index("--effort") + 1] if "--effort" in sys.argv else "high"
    d = chapter_dir(slug)
    dg = load(f"{d}/digest.json")
    user = build_user(dg, f"{d}/refs")
    if "--recheck" in sys.argv:
        tree = load(f"{d}/pattern_tree.json")
    else:
        tree, raw, u = ask_json(SYSTEM, user, effort=effort, tag="pattern_map", ledger=f"{d}/usage.json")
    if tree is None:
        open(f"{d}/pattern_tree.raw.txt", "w").write(raw)  # noqa
        sys.exit("no JSON in the reply (raw saved)")
    if "--recheck" in sys.argv:             # check the saved tree again (after a code change), no model call
        tree = load(f"{d}/pattern_tree.json")
        print("fixed ids:", fix_ids(tree, dg))
        P, stats = check(tree, dg)
        dump(f"{d}/pattern_tree.json", tree)
        dump(f"{d}/coverage.json", {"problems": P, "stats": stats})
        print(json.dumps(stats), "\nproblems:", P)
        sys.exit(0)
    fix_ids(tree, dg)
    P, stats = check(tree, dg)
    if P:                                   # one repair round with the exact problems
        fix = ("The program checked your tree and found these problems. Fix ALL of them and answer with the complete "
               "corrected JSON object.\n- " + "\n- ".join(P))
        tree2, raw2, u2 = ask_json(SYSTEM, user + "\n\n## Your previous answer\n" + json.dumps(tree, ensure_ascii=False) + "\n\n" + fix,
                                   effort=effort, tag="pattern_map_repair", ledger=f"{d}/usage.json")
        if tree2:
            fix_ids(tree2, dg)
            tree, (P, stats) = tree2, check(tree2, dg)
    dump(f"{d}/pattern_tree.json", tree)
    dump(f"{d}/coverage.json", {"problems": P, "stats": stats})
    print(json.dumps(stats), "\nproblems:", len(P))
    for p in P[:30]:
        print(" -", p)
