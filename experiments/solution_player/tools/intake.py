"""Question intake: the owner's CSV of questions -> finished questions -> solutions -> the database.
The whole workflow is in experiments/solution_player/AGENT_GUIDE.md. Run from the repo root with .venv/bin/python.

    PY=.venv/bin/python; T=experiments/solution_player/tools/intake.py
    $PY $T import my_questions.csv intake/chem_batch1.csv --batch chem_batch1 --prefix CHEA
                                             # the owner's CSV (format: intake/sample_questions.csv) -> the work sheet
    $PY $T pyq    intake/test_questions.csv --ids N24T3101,N24T3103 --batch test_questions --prefix TEST
                                             # or start from the collected PYQ dataset (pyq_dataset/data/questions.csv)
    $PY $T specs  intake/blueprints.csv --ids CONC_Q001,... --batch delete
                                             # start a sheet from solutions that already exist (e.g. blueprint rows)
    $PY $T check  intake/test_questions.csv  # what is unfinished in each row; sets status and notes
    $PY $T patterns intake/quad_patterns.csv [--dry-run]
                                             # the owner's pattern tab (models > levels > variants) -> problem_patterns;
                                             # questions name their variants in 'pattern' / 'other_patterns' (patterns.py)
    $PY $T find   "water pollination" [--subject Biology] [--class 12]
                                             # subtopic ids for the subtopic_id column
    $PY $T figure intake/test_questions.csv TEST_Q003 --crop 180,250,330,420
                                             # crop the diagram out of the row's scan (image_path, pixels x0,y0,x1,y1),
                                             # upload it to the question-media bucket, set image_url
    $PY $T figure intake/test_questions.csv TEST_Q003 --none
                                             # the question has no diagram: clear image_url (the scan was only its text)
    $PY $T figure intake/test_questions.csv TEST_Q011 --render
                                             # the row's live figure (column 'figure': {"fig", "params"}) -> its PNG in
                                             # image_url; a loaded row also gets questions.figure_spec and media_url
    $PY $T stub   intake/test_questions.csv  # a solution spec (questions/<solution_id>.json) for each ready row
    $PY $T load   intake/test_questions.csv [--dry-run]
                                             # solved rows -> a questions row + its published solution, linked

The work sheet (a CSV in intake/) is the source of truth for the QUESTION (text, options, key, type, subtopic, batch); the spec in
questions/<solution_id>.json is the source of truth for the SOLUTION, and its question block must match the row
(check says so when they drift; 'stub --refresh' copies the row into the spec again).

Status of a row (check sets it and writes why in the 'check' column; a person may set 'skip'). 'notes' is for people
and is never overwritten:
    todo     something is missing or wrong; 'check' says what
    ready    the question is complete; the next job is its solution (stub, then write the steps)
    solved   the solution builds (every check passes) and matches the row
    loaded   in the database: db_question_id is the questions row, the solution is published and linked
    skip     left out on purpose
"""
import csv
import hashlib
import io
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))
QDIR = os.path.join(ROOT, "questions")
DIST = os.path.join(REPO, "frontend", "solution", "data")
PYQ = os.path.join(REPO, "pyq_dataset", "data", "questions.csv")
PYQ_IMAGES = os.path.expanduser(os.environ.get("PYQ_STORAGE", "~/pyq_storage"))
sys.path.insert(0, REPO)
sys.path.insert(0, HERE)
import patterns  # noqa: E402

COLUMNS = ["key", "status", "check", "batch", "exam", "year", "subject", "chapter", "subtopic", "subtopic_id",
           "pattern", "other_patterns", "difficulty", "question_type", "question_text", "option_1", "option_2", "option_3",
           "option_4", "column_a", "column_b", "answer", "explanation", "image_url", "figure", "image_path", "solution_id", "notes", "db_question_id"]
TYPES = {"mcq", "statements", "assertion_reason", "match", "true_false", "open"}
OPTION_TYPES = {"mcq", "statements", "assertion_reason", "match"}
DB_TYPE = {"mcq": "mcq", "statements": "mcq", "assertion_reason": "mcq", "match": "mtf", "true_false": "tof", "open": "theory"}
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
SHORT = re.compile(r"^[A-Z]{4}_Q\d{3}$")
# INTAKE_GENERATED=1: the rows come from the question factory (experiments/question_factory): marked AI-generated
GENERATED = os.environ.get("INTAKE_GENERATED") == "1"


# ---------------------------------------------------------------- the sheet (CSV)
def read(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for c in COLUMNS:
            r[c] = (r.get(c) or "").replace("\r\n", "\n").strip()
    return rows


def write(path, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def options(r):
    return [r[f"option_{i}"] for i in range(1, 5) if r[f"option_{i}"]]


def column(cell):
    """'A. Typhoid' per line -> [{id, text}]"""
    out = []
    for line in cell.split("\n"):
        m = re.match(r"^\s*([A-Za-z0-9]{1,4})[.)]\s+(.+)$", line)
        if m:
            out.append({"id": m.group(1), "text": m.group(2).strip()})
    return out


def db():
    from dotenv import load_dotenv
    load_dotenv(os.path.join(REPO, ".env"))
    load_dotenv(os.path.join(REPO, "backend", ".env"))
    from supabase import create_client
    return create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])


# ---------------------------------------------------------------- start a sheet
def cmd_pyq(out, ids, batch, prefix):
    """Rows from the collected PYQ dataset. Image-only questions arrive with empty text: finishing them is the job."""
    want = [i.strip() for i in ids.split(",") if i.strip()]
    src = {r["source_id"]: r for r in csv.DictReader(open(PYQ, encoding="utf-8"))}
    rows = read(out) if os.path.exists(out) else []
    have = {r["key"] for r in rows}
    n = len(rows)
    for i in want:
        p = src.get(i)
        if not p:
            sys.exit(f"{i}: not in {PYQ}")
        key = f"pyq:{p['source']}:{i}"
        if key in have:
            continue
        n += 1
        opts = json.loads(p["options_json"]) if p["options_json"] else [p[f"option_{c}"] for c in "abcd"]
        letter = p["answer"].strip().upper()
        rows.append({
            "key": key, "status": "todo", "batch": batch, "exam": p["exam"], "year": p["year"], "subject": p["subject"],
            "question_type": "mcq" if p["question_type"] == "MCQ_SINGLE" else "",
            "question_text": p["question_text"], **{f"option_{k + 1}": (opts[k] if k < len(opts) else "") for k in range(4)},
            "answer": str("ABCD".index(letter) + 1) if len(letter) == 1 and letter in "ABCD" else p["answer"],
            "image_url": p["image_url"], "image_path": os.path.join(PYQ_IMAGES, p["image_path"]) if p["image_path"] else "",
            "solution_id": f"{prefix}_Q{n:03d}",
            "notes": f"{p['exam']} {p['year']} {p['paper']} Q{p['question_number']}; licence {p['license']}; {p['source_url']}"})
    write(out, rows)
    print(f"{out}: {len(rows)} rows ({len(rows) - len(have)} new). Next: check")


# the owner's CSV: one question per row. Only question and answer are required; everything else may be blank.
OWNER = ["id", "question_type", "subject", "class", "chapter", "subtopic", "subtopic_id", "question", "option_1", "option_2",
         "option_3", "option_4", "column_a", "column_b", "answer", "explanation", "pattern", "other_patterns", "difficulty",
         "image_url", "figure", "exam", "year", "notes"]


def owner_answer(raw, opts, qtype):
    """'2', 'B', '(2)' or the option's own text -> the option number; True/False kept; anything else as written."""
    a = raw.strip()
    if qtype in OPTION_TYPES:
        m = re.fullmatch(r"\(?([1-6])\)?", a) or re.fullmatch(r"\(?([A-Fa-f])\)?", a)
        if m:
            v = m.group(1)
            return str(int(v)) if v.isdigit() else str("abcdef".index(v.lower()) + 1)
        norm = lambda x: re.sub(r"\s+", " ", x).strip().lower()
        hit = [i + 1 for i, o in enumerate(opts) if o and norm(o) == norm(a)]
        return str(hit[0]) if len(hit) == 1 else a
    if qtype == "true_false" and a.lower() in ("true", "false", "t", "f"):
        return "True" if a.lower().startswith("t") else "False"
    return a


def cmd_import(src, out, batch, prefix):
    """The owner's CSV -> the work sheet. Rows already in the work sheet (same key) are left alone."""
    with open(src, newline="", encoding="utf-8-sig") as fh:
        given = list(csv.DictReader(fh))
    if not given:
        sys.exit(f"{src}: no rows")
    unknown = [c for c in given[0] if c and c.strip() not in OWNER]
    if unknown:
        print(f"note: columns not used: {', '.join(unknown)} (the format: {', '.join(OWNER)})")
    rows = read(out) if os.path.exists(out) else []
    have = {r["key"] for r in rows}
    n, added = len(rows), 0
    name = os.path.splitext(os.path.basename(src))[0]
    for i, g in enumerate(given, 1):
        g = {k.strip(): (v or "").replace("\r\n", "\n").strip() for k, v in g.items() if k}
        key = f"csv:{name}:{g.get('id') or i}"
        if key in have or not (g.get("question") or g.get("answer")):
            continue
        n += 1
        added += 1
        qtype = (g.get("question_type") or "mcq").strip().lower()
        opts = [g.get(f"option_{k}", "") for k in range(1, 5)]
        rows.append({
            "key": key, "status": "todo", "batch": batch, "subject": g.get("subject", ""), "chapter": g.get("chapter", ""),
            "subtopic": g.get("subtopic", ""), "subtopic_id": g.get("subtopic_id", ""), "question_type": qtype,
            "pattern": g.get("pattern", ""), "other_patterns": g.get("other_patterns", ""), "difficulty": g.get("difficulty", ""),
            "exam": g.get("exam", ""), "year": g.get("year", ""),
            "question_text": g.get("question", ""), **{f"option_{k}": opts[k - 1] for k in range(1, 5)},
            "column_a": g.get("column_a", ""), "column_b": g.get("column_b", ""),
            "answer": owner_answer(g.get("answer", ""), opts, qtype), "explanation": g.get("explanation", ""),
            "image_url": g.get("image_url", ""), "figure": g.get("figure", ""), "solution_id": f"{prefix}_Q{n:03d}",
            "notes": f"from {os.path.basename(src)} row {i}" + (f" (class {g['class']})" if g.get("class") else "")
                     + (f": {g['notes']}" if g.get("notes") else "")})
    write(out, rows)
    print(f"{out}: {len(rows)} rows ({added} new). Next: check")


def cmd_specs(out, ids, batch):
    """Rows from solutions that already exist (their question block), e.g. the blueprint rows in batch 'delete'."""
    sb = db()
    rows = read(out) if os.path.exists(out) else []
    have = {r["solution_id"] for r in rows}
    for sid in [i.strip() for i in ids.split(",") if i.strip()]:
        if sid in have:
            continue
        spec = json.load(open(os.path.join(QDIR, sid + ".json")))
        q, meta, src = spec["question"], spec["meta"], spec.get("source") or {}
        sub = None
        if src.get("question_id"):   # the subtopic of the questions row it was made from
            got = sb.table("questions").select("subtopic_id").eq("id", src["question_id"]).execute().data
            sub = got[0]["subtopic_id"] if got else None
        cols = q.get("columns") or {}
        key = spec["question"]["answer"]
        rows.append({
            "key": f"blueprint:{sid}", "status": "todo", "batch": batch, "subject": meta.get("subject", ""),
            "chapter": meta.get("chapter", ""), "subtopic": meta.get("subtopic", ""), "subtopic_id": sub or "",
            "question_type": q["type"], "question_text": "\n".join(q["stem"]),
            **{f"option_{k + 1}": o["text"] for k, o in enumerate((q.get("options") or [])[:4])},
            "column_a": "\n".join(f"{c['id']}. {c['text']}" for c in cols.get("left", [])),
            "column_b": "\n".join(f"{c['id']}. {c['text']}" for c in cols.get("right", [])),
            "answer": ("True" if key else "False") if isinstance(key, bool) else str(key if key is not None else spec["answer"].get("model", [""])[0]),
            "image_url": q.get("image", ""), "figure": json.dumps(q["figure"], ensure_ascii=False) if q.get("figure") else "",
            "solution_id": sid,
            "notes": f"blueprint of the '{q['type']}' layout" + (f", made from questions row {src['question_id']}" if src.get("question_id") else ", a sample (no questions row)")})
    write(out, rows)
    print(f"{out}: {len(rows)} rows. Next: check")


# ---------------------------------------------------------------- what is unfinished
def problems(r, subtopic_ok, variants=None):
    p = []
    t = r["question_type"]
    if not r["batch"]:
        p.append("no batch")
    if t not in TYPES:
        p.append(f"question_type must be one of {', '.join(sorted(TYPES))}")
    if not r["question_text"]:
        p.append("no question_text" + (" (image only: type it out from image_path)" if r["image_url"] else ""))
    if t in OPTION_TYPES:
        o = options(r)
        if len(o) < 2:
            p.append("needs its options (option_1 ...)")
        if not (r["answer"].isdigit() and 1 <= int(r["answer"]) <= max(len(o), 1)):
            p.append(f"answer must be the keyed option number 1-{len(o) or 4}")
    if t == "match" and (len(column(r["column_a"])) < 2 or len(column(r["column_b"])) < 2):
        p.append("a match question needs column_a and column_b ('A. text' / 'I. text', one per line)")
    if t == "true_false" and r["answer"] not in ("True", "False"):
        p.append("answer must be True or False")
    if t == "open" and not r["answer"]:
        p.append("answer: the expected answer, in a sentence or two")
    if not UUID.match(r["subtopic_id"]):
        p.append("no subtopic_id (find it: intake.py find \"<words>\")")
    elif not subtopic_ok(r["subtopic_id"]):
        p.append(f"subtopic_id {r['subtopic_id']} is not in the subtopics table")
    if not SHORT.match(r["solution_id"]):
        p.append("solution_id must look like TEST_Q001 (4 capitals, _Q, 3 digits)")
    if "$" in r["question_text"] and r["question_text"].count("$") % 2:
        p.append("unpaired $ in question_text")
    if r["difficulty"] and r["difficulty"] not in ("1", "2", "3", "4", "5"):
        p.append("difficulty must be 1-5 (or blank)")
    if variants and UUID.match(r["subtopic_id"]) and not p:
        p += variants.problems(r)
    if r["figure"] and not p:
        p += figure_problems(r)
    return p


# ---------------------------------------------------------------- the question's live figure (questions.figure_spec)
def figure_of(r):
    """The row's 'figure' cell -> {fig, params, caption?} or None. ValueError when it is not that shape."""
    if not r["figure"]:
        return None
    try:
        f = json.loads(r["figure"])
    except json.JSONDecodeError as e:
        raise ValueError(f"figure is not JSON ({e.msg}); write it like {{\"fig\": \"anatomy\", \"params\": {{...}}}}")
    if not isinstance(f, dict) or not isinstance(f.get("fig"), str) or not isinstance(f.get("params", {}), dict) \
            or set(f) - {"fig", "params", "caption"}:
        raise ValueError("figure must be {\"fig\": \"<tool>\", \"params\": {...}, \"caption\": \"...\" (optional)}")
    return f


def figure_png_tag(f):
    return hashlib.md5(json.dumps(f, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]


def figure_problems(r):
    """The tool exists, its values are valid and it draws (tools/check_node.js), it does not show the answer, and the PNG
    in image_url was made from these exact values."""
    try:
        f = figure_of(r)
    except ValueError as e:
        return [str(e)]
    import blocks
    from solspec import Report
    rep, texts = Report("figure"), {}
    blocks.check_node([{"where": "figure", "kind": "figure", "fig": f["fig"], "params": f.get("params", {})}], rep, texts)
    if rep.errors:
        return rep.errors
    leaks = blocks.figure_leaks(spec_question(r), texts.get("figure", []))
    if leaks:
        return [f"the figure shows the answer ({', '.join(leaks)}): label the parts with numbers or letters "
                "(e.g. \"label_mode\": \"numbers\") or leave them blank"]
    if f"_figure_{figure_png_tag(f)}" not in r["image_url"]:
        return [f"no PNG of this figure yet (image_url): intake.py figure <sheet> {r['solution_id']} --render"]
    return []


def spec_question(r):
    """The question block of a spec, from its row."""
    t = r["question_type"]
    q = {"type": t, "stem": [s for s in r["question_text"].split("\n") if s.strip()]}
    if t in OPTION_TYPES:
        q["options"] = [{"text": o} for o in options(r)]
        q["answer"] = int(r["answer"])
    elif t == "true_false":
        q["answer"] = r["answer"] == "True"
    else:
        q["answer"] = r["answer"] or None
    if t == "match":
        q["columns"] = {"left_title": "Column I", "right_title": "Column II", "left": column(r["column_a"]), "right": column(r["column_b"])}
    f = figure_of(r)
    if f:   # drawn live; image_url is only its PNG, for screens that cannot run the figure library
        q["figure"] = f
    elif r["image_url"]:
        q["image"] = r["image_url"]
    return q


def drift(r, spec):
    """Where the spec's question differs from the row (the row wins)."""
    a, b = spec_question(r), dict(spec["question"])
    out = []
    norm = lambda s: re.sub(r"\s+", " ", str(s)).strip()
    if a["type"] != b.get("type"):
        out.append("type")
    if norm(" ".join(a["stem"])) != norm(" ".join(b.get("stem", []))):
        out.append("question text")
    if [norm(o["text"]) for o in a.get("options", [])] != [norm(o["text"]) for o in b.get("options", [])]:
        out.append("options")
    if a["type"] != "open" and a.get("answer") != b.get("answer"):
        out.append("answer")
    if a.get("columns") and [c["text"] for c in a["columns"]["left"] + a["columns"]["right"]] != \
            [c["text"] for c in (b.get("columns") or {}).get("left", []) + (b.get("columns") or {}).get("right", [])]:
        out.append("columns")
    if a.get("image") != b.get("image"):
        out.append("image")
    if a.get("figure") != b.get("figure"):
        out.append("figure")
    return out


def built_ok(sid):
    """The solution builds now (every check passes) and the built file is from this exact spec."""
    import solspec
    src = os.path.join(QDIR, sid + ".json")
    spec = json.load(open(src))
    spec.pop("computed", None)
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    try:
        ok = solspec.build(sid)
    finally:
        sys.stdout = old
    return ok, [l.strip() for l in buf.getvalue().splitlines() if "FAIL" in l][:4]


def cmd_check(path, quiet=False):
    rows = read(path)
    sb = db()
    known = {}
    variants = patterns.Variants(sb)

    def subtopic_ok(sid):
        if sid not in known:
            known[sid] = bool(sb.table("subtopics").select("id").eq("id", sid).execute().data)
        return known[sid]

    for r in rows:
        if r["status"] in ("skip", "loaded"):
            continue
        p = problems(r, subtopic_ok, variants)
        if p:
            r["status"], r["check"] = "todo", "; ".join(p)
            continue
        spec_path = os.path.join(QDIR, r["solution_id"] + ".json")
        if not os.path.exists(spec_path):
            r["status"], r["check"] = "ready", "question complete; next: stub, then write the solution"
            continue
        spec = json.load(open(spec_path))
        d = drift(r, spec)
        if d:
            r["status"], r["check"] = "ready", f"the spec's {', '.join(d)} differs from the row; run stub --refresh"
            continue
        ok, fails = built_ok(r["solution_id"])
        r["status"] = "solved" if ok else "ready"
        r["check"] = "solution builds; next: load" if ok else "solution does not build: " + " | ".join(fails)
    write(path, rows)
    if not quiet:
        for r in rows:
            print(f"{r['solution_id']:10} {r['status']:7} {r['check'][:150]}")
        from collections import Counter
        print(dict(Counter(r["status"] for r in rows)))
    return rows


# ---------------------------------------------------------------- find a subtopic
def cmd_find(words, subject=None, klass=None):
    sb = db()
    classes = {c["id"]: c["name"] for c in sb.table("classes").select("id,name").execute().data}
    subjects = {s["id"]: s for s in sb.table("subjects").select("id,name,class_id").execute().data}
    chapters = {c["id"]: c for c in sb.table("chapters").select("id,name,subject_id").execute().data}
    topics = {t["id"]: t for t in _all(sb, "topics", "id,name,chapter_id")}
    terms = [w.lower() for w in words.split()]
    hits = []
    for s in _all(sb, "subtopics", "id,name,topic_id"):
        t = topics.get(s["topic_id"])
        c = chapters.get(t["chapter_id"]) if t else None
        sj = subjects.get(c["subject_id"]) if c else None
        if not sj:
            continue
        cl = classes.get(sj["class_id"], "?")
        path = f"{cl} › {sj['name']} › {c['name']} › {t['name']} › {s['name']}"
        if subject and subject.lower() not in sj["name"].lower():
            continue
        if klass and cl != f"Class {klass}":
            continue
        score = sum(w in path.lower() for w in terms)
        if score:
            hits.append((score, path, s["id"]))
    for score, path, sid in sorted(hits, key=lambda h: -h[0])[:15]:
        print(f"{sid}  {path}")
    if not hits:
        print("no subtopic matches; try fewer or other words")


def _all(sb, table, cols):
    out, off = [], 0
    while True:
        got = sb.table(table).select(cols).range(off, off + 999).execute().data
        out += got
        if len(got) < 1000:
            return out
        off += 1000


# ---------------------------------------------------------------- a question's diagram
def cmd_figure(path, sid, crop=None, render=False):
    rows = read(path)
    r = next((x for x in rows if x["solution_id"] == sid), None)
    if not r:
        sys.exit(f"{sid}: no such row")
    if render:
        return render_figure(path, rows, r)
    if crop is None:
        r["image_url"] = ""
        write(path, rows)
        print(f"{sid}: no diagram; image_url cleared")
        return
    from PIL import Image
    x0, y0, x1, y1 = (int(v) for v in crop.split(","))
    im = Image.open(r["image_path"]).convert("RGB").crop((x0, y0, x1, y1))
    buf = io.BytesIO()
    im.save(buf, "PNG")
    name = f"{r['batch'] or 'intake'}/{sid}_fig_{hashlib.md5(buf.getvalue()).hexdigest()[:10]}.png"
    sb = db()
    sb.storage.from_("question-media").upload(name, buf.getvalue(), {"content-type": "image/png", "upsert": "true"})
    r["image_url"] = sb.storage.from_("question-media").get_public_url(name).rstrip("?")
    write(path, rows)
    print(f"{sid}: {im.size[0]}x{im.size[1]} diagram -> {r['image_url']}")


def figure_png(f):
    """The figure drawn by the page itself (frontend/solution/figure.html?spec=...), on white, as PNG bytes."""
    import functools
    import http.server
    import threading
    import urllib.parse
    from playwright.sync_api import sync_playwright
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    handler = functools.partial(Quiet, directory=os.path.join(REPO, "frontend"))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}/solution/figure.html?embed=1&spec={urllib.parse.quote(json.dumps(f, ensure_ascii=False))}"
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            page = b.new_page(viewport={"width": 640, "height": 900}, device_scale_factor=2, color_scheme="light")
            page.goto(url)
            page.wait_for_selector("body[data-ready='1']", timeout=30000)
            if page.query_selector(".fig-missing") or not page.query_selector(".qxf svg"):
                sys.exit(f"the figure did not draw: {page.inner_text('#app')[:300]}")
            png = page.query_selector(".qxf").screenshot()
            b.close()
    finally:
        srv.shutdown()
    return png


def render_figure(path, rows, r):
    """The row's live figure -> a PNG in the question-media bucket (image_url), named after the exact values. A row
    already in the database gets its questions row updated too (figure_spec and media_url)."""
    try:
        f = figure_of(r)
    except ValueError as e:
        sys.exit(f"{r['solution_id']}: {e}")
    if not f:
        sys.exit(f"{r['solution_id']}: the row has no figure")
    sb = db()
    if r["db_question_id"]:   # it will be written to the questions row: the column must exist before anything is uploaded
        set_figure(sb, r["db_question_id"], None, None, probe=True)
    png = figure_png(f)
    name = f"{r['batch'] or 'intake'}/{r['solution_id']}_figure_{figure_png_tag(f)}.png"
    sb.storage.from_("question-media").upload(name, png, {"content-type": "image/png", "upsert": "true"})
    r["image_url"] = sb.storage.from_("question-media").get_public_url(name).rstrip("?")
    write(path, rows)
    print(f"{r['solution_id']}: figure '{f['fig']}' -> {r['image_url']}")
    if r["db_question_id"]:
        set_figure(sb, r["db_question_id"], f, r["image_url"])
        print(f"{r['solution_id']}: questions row {r['db_question_id']} updated (figure_spec, media_url)")


def set_figure(sb, qid, f, media_url, probe=False):
    try:
        if probe:
            sb.table("questions").select("figure_spec").eq("id", qid).limit(1).execute()
        else:
            sb.table("questions").update({"figure_spec": f, "media_url": media_url}).eq("id", qid).execute()
    except Exception as e:
        if "figure_spec" in str(e):
            sys.exit("the questions table has no figure_spec column yet: run backend/migrations/20261028_question_figure_spec.sql "
                     "in the Supabase SQL editor first")
        raise


# ---------------------------------------------------------------- a spec to write the solution in
def cmd_stub(path, refresh=False):
    rows = read(path)
    for r in rows:
        if r["status"] not in ("ready", "solved"):
            continue
        p = os.path.join(QDIR, r["solution_id"] + ".json")
        if os.path.exists(p) and not refresh:
            continue
        if os.path.exists(p):   # refresh: the row's question replaces the spec's; the solution part stays
            spec = json.load(open(p))
            old = spec["question"].get("options", [])
            spec["question"] = spec_question(r)
            for o_new, o_old in zip(spec["question"].get("options", []), old):   # the reasons stay with their options
                if o_old.get("why_wrong") and spec["question"]["answer"] != spec["question"]["options"].index(o_new) + 1:
                    o_new["why_wrong"] = o_old["why_wrong"]
            spec["source"] = {**spec.get("source", {}), "source_key": r["key"], **({"explanation": r["explanation"]} if r["explanation"] else {})}
        else:
            spec = {"schema": "qx-solution", "schema_version": "3.2", "question_id": r["solution_id"],
                    "source": {"source_key": r["key"], **({"explanation": r["explanation"]} if r["explanation"] else {})},
                    "meta": {"title": "TODO: a short title (what the question is about)",
                             "chip": " · ".join(x for x in (r["subject"], r["chapter"], r["subtopic"]) if x) or "TODO",
                             "subject": r["subject"] or "TODO"},
                    "question": spec_question(r),
                    "ask": "TODO: what is asked, in one plain sentence",
                    "steps": [{"title": "TODO", "blocks": [{"tool": "text", "data": {"lines": ["TODO"]}}]}],
                    "answer": _answer_stub(r)}
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(spec, fh, indent=1, ensure_ascii=False)
            fh.write("\n")
        print(f"wrote {os.path.relpath(p, REPO)}")


def _answer_stub(r):
    t = r["question_type"]
    if t in OPTION_TYPES:
        return {"option": int(r["answer"])}
    if t == "true_false":
        return {"value": r["answer"]}
    return {"model": ["TODO: the model answer, one sentence per point"]}


# ---------------------------------------------------------------- into the database
def db_row(r, spec):
    t = r["question_type"]
    o = options(r)
    if t in OPTION_TYPES:
        correct = o[int(r["answer"]) - 1]
        qd = {"options": o, "correct_answer": correct}
    elif t == "true_false":
        correct, qd = r["answer"], {"correct_answer": r["answer"]}
    else:
        correct, qd = r["answer"], {"correct_answer": r["answer"]}
    if t == "match":
        qd["column_a"], qd["column_b"] = column(r["column_a"]), column(r["column_b"])
    text = r["question_text"] if t != "match" else r["question_text"].split("\n")[0]
    pyq = r["key"].startswith("pyq:")
    return {
        "question_text": text, "question_type": DB_TYPE[t], "correct_answer": correct, "question_data": qd,
        "subtopic_id": r["subtopic_id"], "batch": r["batch"], "media_url": r["image_url"] or None,
        **({"figure_spec": figure_of(r)} if r["figure"] else {}),   # only when there is one: loads work before the migration
        **({"difficulty_level": int(r["difficulty"])} if r["difficulty"] else {}),
        "is_ai_generated": GENERATED, "explanation": None, "verified": True,
        "verification_data": {"status": "passed", "history": [], "remarks": f"Loaded by intake.py from {r['key']}; the explanation is the "
                              f"published solution in question_solutions ({r['solution_id']})." + (" Official key." if pyq else "")},
        "sources": [{"type": "pyq" if pyq else ("generated" if GENERATED else "blueprint"), "title": r["notes"][:200], "source_key": r["key"]}]}


def cmd_load(path, dry=False):
    rows = cmd_check(path, quiet=True)
    todo = [r for r in rows if r["status"] == "solved"]
    if not todo:
        print("nothing to load: no row is 'solved' (run check)")
        return
    sb = None if dry else db()
    variants = None if dry else patterns.Variants(sb)
    from backend.services import solutions_store
    for r in todo:
        built = json.load(open(os.path.join(DIST, r["solution_id"] + ".json")))
        row = db_row(r, built)
        if dry:
            print(f"{r['solution_id']}: would insert a '{row['question_type']}' question in batch '{r['batch']}' and publish its solution ({r['key']})"
                  + (f", patterns {', '.join(patterns.codes(r['pattern']) + patterns.codes(r['other_patterns']))}" if r["pattern"] else ""))
            continue
        try:
            q = sb.table("questions").insert(row).execute().data[0]
        except Exception as e:
            if "figure_spec" in str(e):
                sys.exit("the questions table has no figure_spec column yet: run backend/migrations/20261028_question_figure_spec.sql "
                         "in the Supabase SQL editor first")
            raise
        sb.table("question_subtopics").upsert([{"question_id": q["id"], "subtopic_id": r["subtopic_id"]}]).execute()
        links = variants.links(r)
        if links:   # the owner's classification: the main variant primary, the others secondary
            sb.table("question_pattern_map").insert([{"question_id": q["id"], "pattern_id": pid, "role": role,
                                                     "mapping_source": "owner", "review_status": "approved"}
                                                    for pid, role in links]).execute()
        old = (built.get("source") or {}).get("question_id")
        built["source"] = {**(built.get("source") or {}), "source_key": r["key"], "question_id": q["id"],
                           **({"copied_from": old} if old and old != q["id"] else {})}
        saved = solutions_store.save_solution(built, r["key"], question_id=q["id"], source_hash=built["computed"]["source_hash"], publish=True)
        r["db_question_id"], r["status"] = q["id"], "loaded"
        r["check"] = f"loaded: questions {q['id']}, solution v{saved['version']} published"
        print(f"{r['solution_id']}: questions row {q['id']} (batch {r['batch']}), solution v{saved['version']} published"
              + (f", {len(links)} pattern link(s)" if links else ""))
        write(path, rows)   # after every row, so a failure halfway leaves an exact record
    write(path, rows)


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if len(a) >= 3 and a[0] == "import":
        cmd_import(a[1], a[2], opt("--batch", "test_questions"), opt("--prefix", "TEST"))
    elif len(a) >= 2 and a[0] == "pyq":
        cmd_pyq(a[1], opt("--ids", ""), opt("--batch", "test_questions"), opt("--prefix", "TEST"))
    elif len(a) >= 2 and a[0] == "specs":
        cmd_specs(a[1], opt("--ids", ""), opt("--batch", "delete"))
    elif len(a) == 2 and a[0] == "check":
        cmd_check(a[1])
    elif len(a) >= 2 and a[0] == "patterns":
        patterns.cmd_patterns(a[1], db(), "--dry-run" in a)
    elif len(a) >= 2 and a[0] == "find":
        cmd_find(a[1], opt("--subject"), opt("--class"))
    elif len(a) >= 3 and a[0] == "figure":
        cmd_figure(a[1], a[2], None if "--none" in a else opt("--crop"), "--render" in a)
    elif len(a) >= 2 and a[0] == "stub":
        cmd_stub(a[1], "--refresh" in a)
    elif len(a) >= 2 and a[0] == "load":
        cmd_load(a[1], "--dry-run" in a)
    else:
        sys.exit(__doc__)
