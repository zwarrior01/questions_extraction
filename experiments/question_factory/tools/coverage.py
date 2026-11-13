"""Coverage audit: which kinds of real exam question does a chapter's pattern map cover, and which not.

  python tools/coverage.py <slug> <refs folder> [--dir <chapter folder>]
    -> <chapter>/auto/coverage_refs.json   every reference question placed in a variant (or none), by Gemini via agy
       <chapter>/auto/COVERAGE.md          per variant: how many references it serves; the uncovered kinds, grouped

The references (PYQ sheets, Aakash) are copyrighted and private: they are read here, never written into the
chapter's committed files except as counts and short descriptions of kinds of question (no question text).
"""
import csv
import glob
import json
import os
import sys

from common import chapter_dir, dump, load
import auto

SCHEMA = {"type": "object", "required": ["rows"], "properties": {"rows": {"type": "array", "items": {
    "type": "object", "required": ["ref", "variant", "fit", "kind"],
    "properties": {"ref": {"type": "string"}, "variant": {"type": "string"},
                   "fit": {"type": "string", "enum": ["exact", "partial", "none"]},
                   "kind": {"type": "string"}}}}}}

TASK = """You classify real exam questions of the chapter "{chapter}" against the chapter's question patterns.
Do not run commands or edit files.

Patterns (variant code: name; the form a question of that variant takes):
{variants}

For EVERY reference question below give: ref (its id), variant (the ONE best variant code, or "" when none fits),
fit ("exact": the question is of that variant's form and skill; "partial": same idea but a different form, situation or
extra step the variant does not ask for; "none": no variant asks this), and kind: a short description (at most 15
words) of what kind of question it is, written in your own words, never copied from the question.

Reference questions (JSON):
{refs}
"""


def read_refs(folder):
    """id, text, options from the library's CSVs (PYQ tabs and Aakash)"""
    out = []
    for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
        name = os.path.basename(f)[:-4]
        if "guide" in name:
            continue
        for i, r in enumerate(csv.DictReader(open(f, newline="", encoding="utf-8"))):
            text = r.get("question_text") or r.get("Question Text") or r.get("Benchmark Question Text") or ""
            if not text.strip():
                continue
            opts = [r.get(k, "") for k in ("option_1", "option_2", "option_3", "option_4", "Option A", "Option B", "Option C", "Option D") if r.get(k)]
            out.append({"id": f"{name}:{r.get('Question ID') or r.get('Anchor ID') or r.get('canonical_question_id') or i}",
                        "source": name, "question": text[:600], "options": [o[:120] for o in opts if o != "N/A"]})
    return out


def main(slug, folder, tree_path=None, d=None):
    d = d or chapter_dir(slug)
    tree = load(tree_path or f"{d}/pattern_tree.json")
    ch = load(f"{d}/chapter.json") or {}
    variants = "\n".join(f"{v['code']}: {v['name']} ({v.get('form', '')[:160]})" for m in tree["models"] for lv in m["levels"] for v in lv["variants"])
    refs = read_refs(folder)
    os.makedirs(f"{d}/auto", exist_ok=True)
    done = {r["ref"]: r for r in load(f"{d}/auto/coverage_refs.json", [])}
    todo = [r for r in refs if r["id"] not in done]
    logdir = os.path.join(auto.RUNS, "logs", slug)
    os.makedirs(logdir, exist_ok=True)
    room = os.path.join(auto.RUNS, slug + ".coverage")
    os.makedirs(room, exist_ok=True)
    schema = os.path.join(room, "schema.json")
    dump(schema, SCHEMA)
    import subprocess
    import threading
    from concurrent.futures import ThreadPoolExecutor
    lock = threading.Lock()

    def one(batch):                       # classification is repetitive: the lighter Gemini, several calls at once
        prompt = TASK.format(chapter=ch.get("chapter", slug), variants=variants,
                             refs=json.dumps([{k: r[k] for k in ("id", "question", "options")} for r in batch], ensure_ascii=False))
        auto.gate("gemini")
        p = subprocess.run(["agy", "--model", auto.GEMINI_LIGHT, "--output-format", "json", "--json-schema", schema, "-p", prompt],
                           capture_output=True, text=True, timeout=900, cwd=room, env=auto.clean_env())
        rows = []
        for line in p.stdout.splitlines()[::-1]:
            if line.startswith("{"):
                try:
                    rows = (json.loads(line).get("structured_output") or {}).get("rows") or []
                    break
                except ValueError:
                    continue
        src = {r["id"]: r["source"] for r in batch}
        with lock:
            for r in rows:
                if r.get("ref") in src:
                    done[r["ref"]] = dict(r, source=src[r["ref"]])
            dump(f"{d}/auto/coverage_refs.json", list(done.values()))
            print(f"{len(done)}/{len(refs)} classified", flush=True)

    with ThreadPoolExecutor(auto.PARALLEL) as ex:
        list(ex.map(one, [todo[i:i + 20] for i in range(0, len(todo), 20)]))
    report(d, tree, list(done.values()), len(refs))


def report(d, tree, rows, n):
    by = {}
    for r in rows:
        by.setdefault(r["variant"] if r["fit"] != "none" else "", []).append(r)
    L = ["# Coverage of real exam questions", "",
         f"{n} reference questions; {len(rows)} classified: "
         f"{sum(1 for r in rows if r['fit'] == 'exact')} exact, {sum(1 for r in rows if r['fit'] == 'partial')} partial, "
         f"{sum(1 for r in rows if r['fit'] == 'none')} not covered by any variant.", "",
         "## Per variant (references served: exact / partial)", "", "| variant | name | exact | partial |", "|---|---|---|---|"]
    for m in tree["models"]:
        for lv in m["levels"]:
            for v in lv["variants"]:
                rs = by.get(v["code"], [])
                L.append(f"| {v['code']} | {v['name']} | {sum(1 for r in rs if r['fit'] == 'exact')} | {sum(1 for r in rs if r['fit'] == 'partial')} |")
    L += ["", "## Not covered by any variant (kinds, in Gemini's words)", ""]
    L += [f"- {r['kind']} ({r['source']})" for r in by.get("", [])]
    L += ["", "## Partial fits (what the variant does not ask)", ""]
    L += [f"- {r['variant']}: {r['kind']} ({r['source']})" for r in rows if r["fit"] == "partial"]
    open(f"{d}/auto/COVERAGE.md", "w").write("\n".join(L) + "\n")
    print(f"wrote {d}/auto/COVERAGE.md")


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], a[a.index("--tree") + 1] if "--tree" in a else None, a[a.index("--dir") + 1] if "--dir" in a else None)
