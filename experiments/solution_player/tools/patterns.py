"""The owner's pattern tab -> problem_patterns: each chapter's models (A) > levels (A1) > variants (A1.2).
Questions link to variants (question_pattern_map, written by intake.py load). Format: intake/template_patterns.csv.

    $PY $T patterns intake/<chapter>_patterns.csv --dry-run   # what would be written, and what is wrong
    $PY $T patterns intake/<chapter>_patterns.csv             # write it; pattern_id and chapter_id come back into the sheet

The tree is parent_id (migration 20261028_pattern_hierarchy.sql); code is a label and may be renamed. A row with a
pattern_id updates that pattern; a row without one adds a pattern (or takes over the current one with the same code in
that chapter, so a second run never duplicates). Patterns missing from the sheet are left alone.
Once a pattern is active its kind, parent and chapter cannot change: write status 'retired' on it (replaced_by: the
new pattern's code) and add the new pattern as its own row, so answers given earlier keep their meaning.
"""
import csv
import os
import re
import uuid

PCOLS = ["class", "subject", "chapter", "chapter_id", "code", "kind", "parent", "name", "description", "common_mistakes",
         "status", "replaced_by", "pattern_id", "check"]
PARENT_KIND = {"model": None, "level": "model", "variant": "level"}
STATUSES = ("active", "draft", "retired")
UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
DB_COLS = "id,chapter_id,code,kind,parent_id,status,name"


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        for c in PCOLS:
            r[c] = (r.get(c) or "").replace("\r\n", "\n").strip()
        r["kind"], r["status"] = r["kind"].lower(), (r["status"] or "active").lower()
    return rows


def write(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=PCOLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def codes(cell):
    """'A1.2, B2.1' (commas, semicolons or new lines) -> ['A1.2', 'B2.1']"""
    return [c.strip() for c in re.split(r"[,;\n]", cell or "") if c.strip()]


# ---------------------------------------------------------------- chapters
def bare(name):
    """'2: Biological Classification' -> 'biological classification'"""
    return re.sub(r"\s+", " ", re.sub(r"^\s*\d+\s*[:.)-]\s*", "", name or "")).strip().lower()


def chapter_list(sb):
    classes = {c["id"]: c["name"] for c in sb.table("classes").select("id,name").execute().data}
    subjects = {s["id"]: s for s in sb.table("subjects").select("id,name,class_id").execute().data}
    out = []
    for c in sb.table("chapters").select("id,name,subject_id").execute().data:
        s = subjects.get(c["subject_id"]) or {}
        out.append({"id": c["id"], "name": c["name"], "subject": s.get("name", ""), "class": classes.get(s.get("class_id"), "")})
    return out


def find_chapter(r, chapters):
    """The row's chapter_id, from chapter_id or from class + subject + chapter names. (id, problem)"""
    if r["chapter_id"]:
        hit = [c for c in chapters if c["id"] == r["chapter_id"]]
        return (r["chapter_id"], None) if hit else (None, f"chapter_id {r['chapter_id']} is not in the chapters table")
    if not r["chapter"]:
        return None, "no chapter"
    hit = [c for c in chapters if bare(c["name"]) == bare(r["chapter"])]
    if r["subject"]:
        hit = [c for c in hit if c["subject"].strip().lower() == r["subject"].strip().lower()] or hit
    if r["class"]:
        want = re.sub(r"\D", "", r["class"])
        hit = [c for c in hit if re.sub(r"\D", "", c["class"]) == want] or hit
    if len(hit) == 1:
        return hit[0]["id"], None
    if not hit:
        return None, f"no chapter named '{r['chapter']}'"
    return None, ("chapter '" + r["chapter"] + "' is in several classes or subjects: fill class and subject, or chapter_id ("
                  + "; ".join(f"{c['class']} {c['subject']}: {c['id']}" for c in hit) + ")")


# ---------------------------------------------------------------- the plan (no database: tested by tests/test_patterns.py)
def plan(rows, existing):
    """rows: the sheet (chapter_id already found); existing: problem_patterns rows of those chapters (DB_COLS).
    Fills each row's pattern_id and check; returns the writes in a safe order, or [] when any row has a problem."""
    by_id = {p["id"]: p for p in existing}
    problems = {i: [] for i in range(len(rows))}
    current = lambda r: r["status"] != "retired"

    seen = {}
    for i, r in enumerate(rows):
        if r["kind"] not in PARENT_KIND:
            problems[i].append("kind must be model, level or variant")
        if r["status"] not in STATUSES:
            problems[i].append("status must be active, draft or retired (blank = active)")
        if not r["code"]:
            problems[i].append("no code")
        if not r["name"]:
            problems[i].append("no name")
        if r["pattern_id"] and r["pattern_id"] not in by_id:
            problems[i].append(f"pattern_id {r['pattern_id']} is not a pattern of this chapter in the database")
        if r["chapter_id"] and r["code"] and current(r):
            k = (r["chapter_id"], r["code"])
            if k in seen:
                problems[i].append(f"code {r['code']} is used twice in this chapter (rows {seen[k] + 2} and {i + 2})")
            seen.setdefault(k, i)

    claimed = {r["pattern_id"] for r in rows if r["pattern_id"]}
    for i, r in enumerate(rows):   # ids first, so parents can be found before anything is written
        if r["pattern_id"]:
            continue
        if not current(r):
            problems[i].append("a pattern can only be retired once it is in the database (it has no pattern_id)")
            continue
        same = [p for p in existing if p["chapter_id"] == r["chapter_id"] and p["code"] == r["code"]
                and p["status"] != "retired" and p["id"] not in claimed]
        r["pattern_id"] = same[0]["id"] if same else str(uuid.uuid4())
        claimed.add(r["pattern_id"])

    def lookup(chapter_id, code):
        """A current pattern of the chapter by code: the sheet's first, then the database's."""
        for r in rows:
            if r["chapter_id"] == chapter_id and r["code"] == code and current(r):
                return {"id": r["pattern_id"], "kind": r["kind"]}
        sheet_ids = {r["pattern_id"] for r in rows}
        for p in existing:
            if p["chapter_id"] == chapter_id and p["code"] == code and p["status"] != "retired" and p["id"] not in sheet_ids:
                return p
        return None

    writes = []
    for i, r in enumerate(rows):
        if problems[i] or not r["chapter_id"]:
            continue
        need = PARENT_KIND[r["kind"]]
        parent_id = None
        if need is None and r["parent"]:
            problems[i].append("a model has no parent (leave parent blank)")
        elif need:
            p = lookup(r["chapter_id"], r["parent"]) if r["parent"] else None
            if not r["parent"]:
                problems[i].append(f"a {r['kind']} needs its parent: the code of its {need}")
            elif not p:
                problems[i].append(f"parent {r['parent']} is not a pattern of this chapter")
            elif p["kind"] != need:
                problems[i].append(f"parent {r['parent']} is a {p['kind']}: a {r['kind']} sits under a {need}")
            else:
                parent_id = p["id"]
        replaced_by = None
        if r["replaced_by"]:
            p = lookup(r["chapter_id"], r["replaced_by"])
            if r["status"] != "retired":
                problems[i].append("replaced_by is only for a retired pattern")
            elif not p:
                problems[i].append(f"replaced_by {r['replaced_by']} is not a current pattern of this chapter")
            else:
                replaced_by = p["id"]
        old = by_id.get(r["pattern_id"])
        if old and old["status"] == "active" and (old["kind"], old["parent_id"], old["chapter_id"]) != (r["kind"], parent_id, r["chapter_id"]):
            problems[i].append(f"{old['code']} is active: its kind, parent and chapter cannot change. Set status 'retired' "
                               "on this row (replaced_by: the new code) and add the new pattern as a new row")
        if problems[i]:
            continue
        fields = {"chapter_id": r["chapter_id"], "code": r["code"], "kind": r["kind"], "parent_id": parent_id,
                  "name": r["name"], "description": r["description"] or None,
                  "common_misconceptions": [m.strip() for m in r["common_mistakes"].split("\n") if m.strip()],
                  "status": r["status"], "sort_order": i}
        writes.append({"row": i, "op": "update" if old else "insert", "id": r["pattern_id"], "fields": fields,
                       "replaced_by": replaced_by})

    for i, r in enumerate(rows):
        r["check"] = "; ".join(problems[i])
    if any(problems.values()):
        for r in rows:
            if r["pattern_id"] not in by_id:
                r["pattern_id"] = ""   # nothing is written: an id is kept only once it is in the database
        return []
    # retire first (frees its code for the new pattern), then models > levels > variants, then the replaced_by links
    order = {"model": 1, "level": 2, "variant": 3}
    writes.sort(key=lambda w: (0 if w["fields"]["status"] == "retired" else order[w["fields"]["kind"]], w["row"]))
    return writes


# ---------------------------------------------------------------- into the database
def cmd_patterns(path, sb, dry=False):
    rows = read(path)
    if not rows:
        raise SystemExit(f"{path}: no rows")
    chapters = chapter_list(sb)
    bad = False
    for r in rows:
        r["chapter_id"], problem = find_chapter(r, chapters)
        r["chapter_id"] = r["chapter_id"] or ""
        if problem:
            r["check"], bad = problem, True
    if bad:
        write(path, rows)
        for i, r in enumerate(rows):
            if r["check"]:
                print(f"row {i + 2} {r['code']}: {r['check']}")
        raise SystemExit("fix the chapters first")
    existing = sb.table("problem_patterns").select(DB_COLS).in_("chapter_id", sorted({r["chapter_id"] for r in rows})).execute().data
    ids = [r["pattern_id"] for r in rows if r["pattern_id"] and r["pattern_id"] not in {p["id"] for p in existing}]
    if ids:   # a pattern_id from another chapter: plan() reports it
        existing += sb.table("problem_patterns").select(DB_COLS).in_("id", ids).execute().data
        existing = [p for p in existing if p["chapter_id"] in {r["chapter_id"] for r in rows}]
    writes = plan(rows, existing)
    if not writes:
        if not dry:
            write(path, rows)
        for i, r in enumerate(rows):
            if r["check"]:
                print(f"row {i + 2} {r['code']}: {r['check']}")
        raise SystemExit("nothing written: fix the rows above" if any(r["check"] for r in rows) else "nothing to write")
    for w in writes:
        f = w["fields"]
        print(f"{'would ' if dry else ''}{w['op']} {f['kind']:7} {f['code']:8} {f['status']:7} {f['name']}")
        if dry:
            continue
        if w["op"] == "insert":
            sb.table("problem_patterns").insert({"id": w["id"], **f, "required_skills": []}).execute()
        else:
            sb.table("problem_patterns").update(f).eq("id", w["id"]).execute()
    for w in writes:
        if w["replaced_by"] and not dry:
            sb.table("problem_patterns").update({"replaced_by": w["replaced_by"]}).eq("id", w["id"]).execute()
    if dry:
        print(f"dry run: {len(writes)} patterns, nothing written")
        return
    for r in rows:
        r["check"] = "in the database"
    write(path, rows)
    print(f"{path}: {len(writes)} patterns written; pattern_id filled in")


# ---------------------------------------------------------------- for intake.py: a question's variants
class Variants:
    """subtopic -> its chapter -> that chapter's current variants by code (cached)."""

    def __init__(self, sb):
        self.sb, self.chapter, self.codes = sb, {}, {}

    def chapter_of(self, subtopic_id):
        if subtopic_id not in self.chapter:
            s = self.sb.table("subtopics").select("topic_id").eq("id", subtopic_id).execute().data
            t = self.sb.table("topics").select("chapter_id").eq("id", s[0]["topic_id"]).execute().data if s else []
            self.chapter[subtopic_id] = t[0]["chapter_id"] if t else None
        return self.chapter[subtopic_id]

    def of(self, subtopic_id):
        ch = self.chapter_of(subtopic_id)
        if ch and ch not in self.codes:
            got = self.sb.table("problem_patterns").select("id,code,kind,status").eq("chapter_id", ch).execute().data
            self.codes[ch] = {p["code"]: p for p in got if p["status"] != "retired"}
        return self.codes.get(ch, {})

    def problems(self, r):
        """The row's pattern and other_patterns: current variants of its subtopic's chapter, each once."""
        main, more = codes(r["pattern"]), codes(r["other_patterns"])
        out = []
        if len(main) > 1:
            out.append("pattern: one main variant (put the others in other_patterns)")
        if more and not main:
            out.append("other_patterns needs the main variant in pattern")
        if set(main) & set(more) or len(set(more)) != len(more):
            out.append("a variant is given twice in pattern / other_patterns")
        if not (main or more):
            return out
        have = self.of(r["subtopic_id"])
        if not have:
            out.append("the chapter of this subtopic has no patterns yet (load the patterns tab: intake.py patterns <sheet>)")
            return out
        for c in main + more:
            p = have.get(c)
            if not p:
                out.append(f"pattern {c} is not a pattern of this question's chapter")
            elif p["kind"] != "variant":
                out.append(f"pattern {c} is a {p['kind']}: questions link to variants")
        return out

    def links(self, r):
        """[(pattern_id, role)] for the row: the main variant primary, the others secondary."""
        have = self.of(r["subtopic_id"])
        return [(have[c]["id"], "primary") for c in codes(r["pattern"])] + [(have[c]["id"], "secondary") for c in codes(r["other_patterns"])]
