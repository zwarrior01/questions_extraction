"""Load the question factory's wordless solutions into the database (question_solutions, kind 'wordless'), for the
practice page (frontend/solution/wordless.html).

    # from the repo root; a chapter folder is the factory's chapters/<slug> (export/review/problems.js + plans/)
    .venv/bin/python experiments/solution_player/tools/load_wordless.py <chapter folder> [...]            # checks only
    .venv/bin/python experiments/solution_player/tools/load_wordless.py <chapter folder> [...] --apply    # students see them

A spec is linked to a question through the worked solution already in the database: the factory id
(<slug>-<variant>, e.g. physics_mechanical_properties_of_fluids-A2.2) is the end of that row's source_key
(csv:intake_<batch>:<factory id>), and the wordless row gets the same source_key and question_id.

The factory sometimes rewrites a variant after its question was loaded, so a spec is only linked when it still matches
the question in the database: the same options (by their numbers), the same correct option, and mostly the same
numbers in the question. Anything else is listed and skipped. A spec already published with the same plan is skipped
too, so running it again is safe. Needs migration 20261111_wordless_solutions.sql and SUPABASE_SERVICE_ROLE_KEY.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)

ENGINE = os.path.join(REPO, "frontend", "solution", "wordless", "engine.js")
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻−", "0123456789--")


def numbers(text):
    """The numeric values in a question or option, whatever the notation: plain text, unicode powers or LaTeX.
    4.5×10³ = 4500, \tfrac{3}{2} = 3/2 = 1.5, and unit powers (cm⁻¹, m s^{-2}) are not numbers. Rounded to 4
    significant figures so formatting never matters."""
    t = str(text or "").replace("−", "-")
    t = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+", lambda m: "^{" + m.group().translate(SUP) + "}", t)
    t = re.sub(r"\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)", t)
    t = re.sub(r"\\(times|cdot)", "×", t)
    t = re.sub(r"(?<=\d),(?=\d{3}\b)", "", t)                                           # 1,000 -> 1000
    num = r"\d+(?:\.\d+)?"
    t = re.sub(rf"({num})\s*[×x]\s*10\s*\^\s*\{{?\s*(-?\d+)\s*\}}?",
               lambda m: f" {float(m.group(1)) * 10 ** int(m.group(2)):.6e} ", t)        # a × 10^b
    t = re.sub(r"(?<![\d.])10\s*\^\s*\{?\s*(-?\d+)\s*\}?", lambda m: f" {10.0 ** int(m.group(1)):.6e} ", t)
    t = re.sub(r"\^\s*\{?\s*-?\d+\s*\}?", " ", t)                                       # unit powers
    t = re.sub(rf"\(?({num})\)?\s*/\s*\(?({num})\)?",
               lambda m: f" {float(m.group(1)) / float(m.group(2)):.6e} " if float(m.group(2)) else m.group(0), t)
    return [float(f"{float(x):.4g}") for x in re.findall(rf"{num}(?:e[+-]\d+)?", t)]


def read_specs(chapter):
    src = open(os.path.join(chapter, "export", "review", "problems.js"), encoding="utf-8").read()
    return json.loads(src[src.index("["): src.rindex("]") + 1])


def acts(spec, key):
    return [a[key] for s in spec["steps"] for a in s["acts"] if key in a]


def mismatch(spec, q):
    """Why this spec is not the solution of database question q, or None when it is."""
    qd = q.get("question_data") or {}
    db_opts, key = qd.get("options") or [], qd.get("correct_answer")
    if key not in db_opts:
        return "no usable answer key in the database"
    opts = acts(spec, "options")
    opts = [o["tex"] for o in opts[0]] if opts else []
    if len(opts) != len(db_opts) or any(numbers(a) != numbers(b) for a, b in zip(opts, db_opts)):
        return "options differ"
    chosen = acts(spec, "choose")
    if not chosen or "abcdefgh".index(chosen[0]) != db_opts.index(key):
        return f"chooses {chosen[0] if chosen else 'nothing'}, the key is {'abcdefgh'[db_opts.index(key)]}"
    a, b = set(numbers(spec["question"])), set(numbers(q.get("question_text")))
    if (a or b) and len(a & b) < 0.6 * len(a | b):
        return "question numbers differ"
    return None


def main(argv):
    chapters = [a for a in argv if not a.startswith("-")]
    if not chapters:
        sys.exit(__doc__)
    apply = "--apply" in argv
    from dotenv import load_dotenv
    load_dotenv(os.path.join(REPO, ".env"))
    from backend.services import notes_store, solutions_store

    sb = notes_store._service_client()
    try:
        sb.table("question_solutions").select("kind").limit(1).execute()
    except Exception as e:
        sys.exit(f"question_solutions has no kind column yet: apply backend/migrations/20261111_wordless_solutions.sql "
                 f"in the Supabase SQL editor first ({e})")
    def all_rows(query, page=1000):   # PostgREST returns at most 1,000 rows per request
        rows = []
        while True:
            got = query.range(len(rows), len(rows) + page - 1).execute().data
            rows += got
            if len(got) < page:
                return rows

    worked = all_rows(sb.table("question_solutions").select("source_key,question_id").eq("status", "published")
                      .eq("kind", "worked").like("source_key", "csv:%").order("id"))
    by_factory_id = {r["source_key"].rsplit(":", 1)[1]: r for r in worked if r.get("question_id")}
    have = {r["source_key"]: r["source_hash"] for r in all_rows(sb.table("question_solutions")
            .select("source_key,source_hash").eq("status", "published").eq("kind", "wordless").order("id"))}
    engine = "wsp-engine-" + hashlib.md5(open(ENGINE, "rb").read()).hexdigest()[:8]

    todo, skipped = [], []
    for chapter in chapters:
        specs = [s for s in read_specs(chapter) if s["id"] in by_factory_id]
        qids = list({by_factory_id[s["id"]]["question_id"] for s in specs})
        qs = {q["id"]: q for q in sb.table("questions").select("id,question_text,question_data")
              .in_("id", qids).execute().data} if qids else {}
        for spec in specs:
            row = by_factory_id[spec["id"]]
            plan_path = os.path.join(chapter, "plans", spec["id"] + ".json")
            why = ("no plan file" if not os.path.exists(plan_path) else
                   "question not found" if row["question_id"] not in qs else mismatch(spec, qs[row["question_id"]]))
            if why:
                skipped.append((spec["id"], why))
                continue
            plan = json.load(open(plan_path, encoding="utf-8"))
            digest = hashlib.md5(json.dumps(plan, sort_keys=True).encode()).hexdigest()
            if have.get(row["source_key"]) == digest:
                skipped.append((spec["id"], "already published"))
                continue
            todo.append((spec, plan, digest, row, os.path.relpath(plan_path, os.path.expanduser("~"))))

    print(f"{len(todo)} to load, {len(skipped)} skipped")
    for fid, why in skipped:
        print(f"  skip {fid}: {why}")
    if not apply:
        print("checks only: add --apply to load them")
        return
    for spec, plan, digest, row, plan_path in todo:
        report = {"linked_by": "factory id in the worked row's source_key; options, key and numbers matched",
                  "plan_file": "~/" + plan_path, "answers": spec.get("answers"), "chosen": acts(spec, "choose")[0]}
        solutions_store.save_solution(spec, row["source_key"], question_id=row["question_id"], source_hash=digest,
                                      publish=True, kind="wordless", plan=plan, report=report, short_id=spec["id"],
                                      schema_version=plan.get("schema", "wsp-1"), built_by=engine)
        print(f"  loaded {spec['id']} -> {row['question_id']}")


if __name__ == "__main__":
    main(sys.argv[1:])
