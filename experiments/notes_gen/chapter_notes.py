"""
Generate study notes for a whole chapter, one note per NCERT topic, plus a manifest for the chapter page.

    python experiments/notes_gen/chapter_notes.py <chapter_id>                      # every NCERT topic
    python experiments/notes_gen/chapter_notes.py <chapter_id> --topics 2.1,2.4     # some topics
    python experiments/notes_gen/chapter_notes.py <chapter_id> --reuse 2.3=<note.json>
    python experiments/notes_gen/chapter_notes.py <chapter_id> --manifest-only      # rebuild manifest from files
    python experiments/notes_gen/chapter_notes.py <chapter_id> --model gpt-5.6-terra [--fallback <model>]

Reads chapters/topics/subtopics from Supabase and the textbook PDF (read-only). Writes only local files:
frontend/notes/data/chapters/<chapter_id>/<topic>.note.json, verify/<topic>.verify.json, manifest.json,
and appends run costs to experiments/notes_gen/chapter_runs.json. Models: registry task "notes".
"""

import json
import os
import re
import unicodedata
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import notes_core as core  # noqa: E402  (loads backend/.env)
import generate_notes as g  # noqa: E402
import textbook_outline as tob  # noqa: E402
from backend.services.chapter_sources import get_chapter_record  # noqa: E402
from backend.services.model_registry import get_task_fallback, get_task_model  # noqa: E402
from backend.services.supabase_service import get_chapter_taxonomy, get_supabase_client  # noqa: E402

DATA = os.path.join(ROOT, "frontend", "notes", "data", "chapters")
RUNS = os.path.join(HERE, "chapter_runs.json")
# topic 2.3 keeps the concept keys the sample student answers are tagged with
KNOWN = {"c303d4c5-e6f7-4a8b-0c1d-2e3f4a5b6c7d": {"subtopics": g.SUBTOPICS, "concepts": g.CONCEPTS}}


def chapter_meta(chapter_id: str) -> dict:
    ch = get_chapter_record(chapter_id) or {}
    subject, cls = "Physics", 11
    try:
        sub = get_supabase_client().table("subjects").select("*").eq("id", ch.get("subject_id")).execute().data
        if sub:
            subject = sub[0].get("name") or subject
            m = re.search(r"\d+", str(sub[0].get("class_level") or sub[0].get("grade") or ""))
            cls = int(m.group(0)) if m else cls
    except Exception:
        pass
    meta = {"id": chapter_id, "number": ch.get("sequence_order"), "name": re.sub(r"^\d+\s*:\s*", "", ch.get("name") or "").title(),
            "subject": subject.title() if subject.isupper() else subject, "class": cls}
    # the DB "subject" row is sometimes a unit (e.g. Human Physiology); the figure bank records the real subject
    bank = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{chapter_id}.json")
    if os.path.exists(bank):
        b = json.load(open(bank, encoding="utf-8"))
        meta.update(subject=b.get("subject") or meta["subject"], unit=b.get("unit"))
    return meta


def order_subtopics(subs: list, source: str) -> list:
    """Subtopics in the order the textbook introduces them (first appearance of their distinctive words)."""
    low = source.lower()
    # a word in more than one name ("chemistry" in "Importance of Chemistry" and "Development of Chemistry") says
    # nothing about where either begins
    seen = [w for s in subs for w in set(re.findall(r"[a-z]{5,}", s["name"].lower()))]
    shared = {w for w in seen if seen.count(w) > 1}

    def pos(name):
        words = [w for w in re.findall(r"[a-z]{5,}", name.lower()) if w not in ("motion", "velocity", "acceleration") and w not in shared]
        hits = [low.find(w) for w in words if low.find(w) >= 0]
        return min(hits) if hits else len(low)

    # a subtopic with its book number (the subtopics.section_number column, or a name like "1.2.1 Species") goes by that
    # number: an opening sentence that lists every rank ("kingdom, phylum, class, order...") or an Objectives box would
    # otherwise scramble them; un-numbered ones (the section's opening text) come first, in order of appearance
    def number(s):
        m = re.match(r"\s*(\d+(?:\.\d+)+)\.?\s", s["section_number"] + " " if s.get("section_number") else s["name"])
        return m.group(1) if m else None

    def key(s):
        n = number(s)
        return (1, [int(x) for x in n.split(".")], 0) if n else (0, [], pos(s["name"]))

    # Better, when the text shows it: every subtopic at the place its heading stands in the book. A numbered one at its
    # "2.6.4 ..." line, an un-numbered one at a heading line with the same words ("**Photoelectric Effect**"): Ch 2's
    # Aufbau, Pauli and Hund sit inside 2.6.4 and must not jump ahead of 2.6.1.
    def tokens(t):
        t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
        return {w[:-1] if w.endswith("s") and len(w) > 4 else w for w in re.findall(r"[a-z]{3,}", t)} - {"the", "and", "for"}

    lines, at = [], 0
    for ln in source.split("\n"):
        lines.append((at, ln))
        at += len(ln) + 1

    def heading_pos(s):
        n = number(s)
        if n:
            hit = next((p for p, ln in lines if re.match(r"\W*" + re.escape(n) + r"\.?\s", ln)), None)
            if hit is not None:
                return hit
        want = tokens(re.sub(r"^\s*\d+(?:\.\d+)+\.?\s*", "", s["name"]))
        for p, ln in lines:
            got = tokens(ln)
            if want and len(ln) < 120 and want <= got and len(got) <= len(want) + 3:
                return p
        return None

    found = [heading_pos(s) for s in subs]
    if all(p is not None for p in found) and len(set(found)) == len(found):
        return [s for _, s in sorted(zip(found, subs), key=lambda x: x[0])]
    return sorted(subs, key=key)


# The chapter's "Objectives" box (a bullet list of everything the unit teaches) sits in the first section's text. It is
# not that section's content: the keyword and coverage checks would make the note teach the whole chapter there.
def strip_objectives(text: str) -> str:
    """Drop the "Objectives" heading, its lead-in line ("After studying this unit…") and its bullets."""
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines) if re.fullmatch(r"\W*Objectives\W*", l.strip(), re.I)), None)
    if start is None:
        return text
    end, bullets = start + 1, 0
    while end < len(lines):
        l = lines[end].strip()
        if l.startswith(("•", "-", "–")):
            bullets += 1
        elif l and (bullets or end - start > 3):   # the first paragraph after the bullets
            break
        end += 1
    return text if not bullets else "\n".join(lines[:start] + lines[end:])


def _find_anchor(text: str, anchor: str) -> int:
    """Position of a quoted phrase in the section, ignoring spacing, case and PDF hyphenation."""
    want = tob.norm(anchor)[:40]
    if len(want) < 12:
        return -1
    letters, where = [], []
    for i, ch in enumerate(text):
        if ch.isalpha():
            letters.append(ch.lower())
            where.append(i)
    hit = "".join(letters).find(want)
    return where[hit] if hit >= 0 else -1


def propose_subtopics(chapter: dict, num: str, title: str, source: str, book_subs: list, model: str) -> dict:
    """A section the database has no topic for: Muse splits it into subtopics in textbook order, each anchored to the
    exact words where it begins, and code checks every anchor is really in the text. Proposal only (local file)."""
    hints = ("The book's own sub-headings (use them as subtopics, keep their wording):\n" +
             "\n".join(f"- {s}" for s in book_subs) + "\n\n") if book_subs else ""
    prompt = (f"You are organising NCERT {chapter['subject']} Class {chapter['class']}, Chapter {chapter['number']} "
              f"{chapter['name']}, section {num} {title}, into subtopics for a question bank and study notes.\n\n"
              "Split the section into 2-6 subtopics, in the order the textbook teaches them. Each subtopic is one idea a "
              "teacher would test on its own (a definition with its properties, a law, a derivation, a named application). "
              "Worked examples belong to the subtopic they practise; do not make a subtopic out of an example.\n"
              "Names: short, exam-style, no numbering (e.g. \"Impulse\", \"Newton's second law in component form\").\n"
              "starts_with: copy the first 8-12 words of the paragraph where the subtopic begins, EXACTLY as in the text.\n\n"
              f"{hints}Return ONLY JSON: {{\"subtopics\": [{{\"name\": \"...\", \"starts_with\": \"...\", \"covers\": \"one line\"}}]}}\n\n"
              f"Section text:\n<<<\n{source}\n>>>\n")
    raw, info = core.realtime(model, prompt)
    body = g.parse_json(raw) or {}
    subs, last = [], -1
    for s in body.get("subtopics") or []:
        name = (s.get("name") or "").strip()
        if not name:
            continue
        pos = _find_anchor(source, s.get("starts_with") or "")
        key = core.slug(name)
        subs.append({"key": key, "id": f"new:{num}:{key}", "name": name, "covers": s.get("covers"),
                     "starts_with": s.get("starts_with"), "anchor_found": pos >= 0, "in_order": pos > last})
        last = max(last, pos)
    return {"number": num, "title": title, "model": model, "usd": info.get("usd"), "seconds": info.get("seconds"),
            "subtopics": subs, "checked": {"anchors_found": sum(s["anchor_found"] for s in subs),
                                           "in_textbook_order": all(s["in_order"] for s in subs), "count": len(subs)}}


def proposals_path(chapter_id: str) -> str:
    return os.path.join(tob.OUT_DIR, f"{chapter_id}.proposals.json")


def load_proposals(chapter_id: str) -> dict:
    p = proposals_path(chapter_id)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def topic_configs(chapter_id: str, only: set = None, propose: bool = True, force: bool = False) -> tuple:
    """Textbook-first: every section the book really has becomes a topic config, whether or not the DB has it.
    matched  -> DB topic id + DB subtopics (ordered as the book teaches them)
    book-only / matched without subtopics -> subtopics proposed by the model (cached in outlines/<id>.proposals.json),
                ids "new:<num>:<key>", so the page works now and the personal layer switches on once topics are mapped
    not-in-book / heading-only -> skipped with a reason, shown dashed in the topic bar."""
    chapter = chapter_meta(chapter_id)
    report = tob.chapter_outline(chapter_id)
    outline = report.pop("_outline")
    comp = report["completeness"]
    if not comp["complete"] and not force:
        # subtopics and notes are only as good as the topic list under them: stop before spending anything
        raise SystemExit(f"{chapter['name']}: topic list is not complete, nothing generated.\n  - " +
                         "\n  - ".join(comp["blockers"]) + "\n(see experiments/notes_gen/outlines/" + chapter_id +
                         ".json; --force to generate anyway)")
    tax = {t["id"]: t for t in get_chapter_taxonomy(chapter_id)}
    proposals, model = load_proposals(chapter_id), get_task_model("notes")
    bank = core.bank_figures(chapter_id)   # textbook figures already drawn, placed by the model and linked from the text
    cfgs, skipped = [], []
    for row in report["rows"]:
        num = row["number"]
        if num is None or (only and num not in only):
            continue   # custom (unnumbered) topics: see the taxonomy merge plan
        db = tax.get((row.get("db_topic") or {}).get("id"))
        name = re.sub(r"^\d{1,2}\.\d{1,2}\s+", "", db["name"]) if db else row["title"]
        if row["status"] in ("not-in-book", "heading-only"):
            skipped.append({"number": num, "id": db["id"] if db else None, "name": name, "status": "not-in-textbook",
                            "note": "This section has no body text in the current NCERT book (rationalised syllabus)."})
            continue
        source = strip_objectives(tob.section_text(outline, num))
        known = KNOWN.get(db["id"]) if db else None
        topic = {"id": db["id"] if db else None, "number": num, "name": name}
        if known:
            subs = known["subtopics"]
        elif db and db.get("subtopics"):
            subs = [{"key": core.slug(s["name"]), "id": s["id"], "name": s["name"]} for s in order_subtopics(db["subtopics"], source)]
        else:
            if num not in proposals:
                if not propose:
                    skipped.append({"number": num, "id": None, "name": name, "status": "needs-subtopics",
                                    "note": "In the book, not in the database yet."})
                    continue
                proposals[num] = propose_subtopics(chapter, num, row["title"], source, row.get("book_subsections") or [], model)
                with open(proposals_path(chapter_id), "w", encoding="utf-8") as fh:
                    json.dump(proposals, fh, ensure_ascii=False, indent=1)
            subs = [{k: s[k] for k in ("key", "id", "name")} for s in proposals[num]["subtopics"]]
            topic["unmapped"] = True   # the page shows it; no DB topic yet, so no personal layer
        cfgs.append({"chapter": chapter, "topic": topic,
                     "source": f"NCERT {chapter['subject']} Class {chapter['class']}, Chapter {chapter['number']} ({chapter['name']}), Section {num}",
                     "source_text": source, "subtopics": subs, "concepts": known["concepts"] if known else None,
                     "figures": core.section_figures(bank, num),
                     "out_path": os.path.join(DATA, chapter_id, f"{num}.note.json")})
    cfgs.sort(key=lambda c: [int(x) for x in c["topic"]["number"].split(".")])
    return chapter, cfgs, skipped


def verify_topic(cfg: dict) -> dict:
    """Jev coverage summary for the manifest (and the reviewer view)."""
    note = json.load(open(cfg["out_path"], encoding="utf-8"))
    statements, ans = core.coverage_verdicts(note, cfg["source_text"])
    cov = {k: {"statement": statements[int(k[1:])], "verdict": a.choice, "confidence": round(a.confidence, 3)} for k, a in ans.items()}
    vdir = os.path.join(os.path.dirname(cfg["out_path"]), "verify")
    os.makedirs(vdir, exist_ok=True)
    with open(os.path.join(vdir, f"{cfg['topic']['number']}.verify.json"), "w", encoding="utf-8") as fh:
        json.dump({"model": "jev", "coverage": cov, "blocks": {}, "keywords": {}}, fh, ensure_ascii=False, indent=1)
    vs = [c["verdict"] for c in cov.values()]
    return {v: vs.count(v) for v in ("covered", "partly", "missing", "contradicted")}


def textbook_check(chapter_id: str) -> dict:
    """Book vs database summary from the outline report, so gaps are visible next to the notes."""
    p = os.path.join(tob.OUT_DIR, f"{chapter_id}.json")
    if not os.path.exists(p):
        return {}
    r = json.load(open(p, encoding="utf-8"))
    return {"counts": r.get("counts"), "problems": r.get("problems"), "generated": r.get("generated")}


def write_manifest(chapter: dict, cfgs: list, skipped: list, runs: dict):
    path = os.path.join(DATA, chapter["id"], "manifest.json")
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"topics": []}
    by_num = {t["number"]: t for t in old.get("topics", [])}
    for cfg in cfgs:
        if not os.path.exists(cfg["out_path"]):
            continue
        note = json.load(open(cfg["out_path"], encoding="utf-8"))
        r = runs.get(cfg["topic"]["number"], {})
        prev = by_num.get(cfg["topic"]["number"], {})
        by_num[cfg["topic"]["number"]] = {
            **prev, **cfg["topic"], "file": os.path.basename(cfg["out_path"]), "status": "ready",
            # in the note's (textbook) order
            "subtopics": [{"id": s.get("id"), "key": s.get("key"), "name": s.get("name")} for s in note.get("subtopics") or []],
            "model": (note.get("author") or {}).get("model"), "mode": (note.get("author") or {}).get("mode"),
            "generated_on": note.get("generated_on"),
            **({"usd": r["total"]["usd"], "remaining_problems": len(r["remaining_problems"])} if r.get("total") else {}),
            **({"jev": r["jev"]} if r.get("jev") else {})}
    for s in skipped:
        by_num.setdefault(s["number"], s)
    topics = sorted(by_num.values(), key=lambda t: [int(x) for x in t["number"].split(".")])
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"schema": "qx-notes-chapter/v1", "chapter": chapter, "updated": time.strftime("%Y-%m-%d %H:%M"),
                   "topics": topics, "textbook_check": textbook_check(chapter["id"])}, fh, ensure_ascii=False, indent=1)
    return path


def store_in_db(chapter_id: str, numbers: set = None, source_hashes: dict = None, publish: bool = True) -> None:
    """Store the chapter's ready notes (files written by this script) in the chapter_notes table. Freshly generated notes
    go in as drafts (publish=False) until a person has reviewed them; `--store-only` publishes the reviewed files.
    Skips a topic whose published note is already identical. Needs SUPABASE_SERVICE_ROLE_KEY in backend/.env."""
    from backend.services import notes_store
    from backend.services.supabase_service import get_supabase_client
    folder = os.path.join(DATA, chapter_id)
    manifest = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8"))
    db_topics = {t["section_number"]: t["id"] for t in get_supabase_client().table("topics").select("id,section_number")
                 .eq("chapter_id", chapter_id).execute().data or [] if t.get("section_number")}
    for t in manifest["topics"]:
        num = t["number"]
        if t.get("status") != "ready" or (numbers and num not in numbers):
            continue
        content = json.load(open(os.path.join(folder, t["file"]), encoding="utf-8"))
        if notes_store.published_note(chapter_id, num) == content:
            print(f"   db {num}: already published, unchanged", flush=True)
            continue
        vpath = os.path.join(folder, "verify", f"{num}.verify.json")
        verification = {"jev": t.get("jev"), "remaining_problems": t.get("remaining_problems"),
                        "report": json.load(open(vpath, encoding="utf-8")) if os.path.exists(vpath) else None}
        try:
            row = notes_store.save_note(chapter_id, num, t["name"], content, topic_id=db_topics.get(num) or t.get("id"),
                                        subtopics=t.get("subtopics"), verification=verification, model=t.get("model"),
                                        cost_usd=t.get("usd"), source_hash=(source_hashes or {}).get(num), publish=publish)
        except notes_store.NotesStoreUnavailable as e:
            print(f"   db: {e}", flush=True)
            return
        print(f"   db {num}: {'published' if publish else 'saved as draft'} version {row['version']}", flush=True)


def main():
    args = sys.argv[1:]
    chapter_id = args[0]
    if "--store-only" in args:   # publish the existing note files to the database, no generation
        store_in_db(chapter_id, set(args[args.index("--topics") + 1].split(",")) if "--topics" in args else None)
        return
    only = set(args[args.index("--topics") + 1].split(",")) if "--topics" in args else None
    reuse = dict(x.split("=", 1) for x in args[args.index("--reuse") + 1].split(";")) if "--reuse" in args else {}
    plan = "--plan" in args   # free: outline + what would be generated, no model calls
    chapter, cfgs, skipped = topic_configs(chapter_id, only, propose=not plan, force="--force" in args)
    print(f"{chapter['name']}: {len(cfgs)} topics with textbook text, {len(skipped)} without "
          f"({', '.join(s['number'] + ' ' + s['status'] for s in skipped)})", flush=True)
    for cfg in cfgs:
        t = cfg["topic"]
        print(f"   {t['number']:6} {'NEW ' if t.get('unmapped') else 'DB  '} {t['name'][:50]:50} {len(cfg['subtopics'])} subtopics, "
              f"{len(cfg['source_text'])} chars", flush=True)
    if plan or "--propose-only" in args:
        return
    runs = {}
    if "--manifest-only" not in args:
        primary, fallback = get_task_model("notes"), get_task_fallback("notes")
        if "--model" in args:      # e.g. --model gpt-5.6-terra (chemistry notes); the registry's notes model stays the fallback
            primary, fallback = args[args.index("--model") + 1], primary if "--fallback" not in args else args[args.index("--fallback") + 1]
        todo = []
        for cfg in cfgs:
            num = cfg["topic"]["number"]
            if num in reuse:
                os.makedirs(os.path.dirname(cfg["out_path"]), exist_ok=True)
                shutil.copyfile(os.path.join(ROOT, reuse[num]), cfg["out_path"])
                runs[num] = {"reused": reuse[num]}
            else:
                todo.append(cfg)

        def go(cfg):
            try:
                r = core.run_topic(cfg, primary, fallback, force_fallback="--force-fallback" in args)
            except Exception as e:
                r = {"topic": cfg["topic"]["number"], "error": f"{type(e).__name__}: {e}"}
            print(f"   {cfg['topic']['number']}: {r.get('model')} {r.get('mode')} ${r.get('total', {}).get('usd')} "
                  f"{r.get('total', {}).get('seconds')}s, {len(r.get('remaining_problems') or [])} problems left {r.get('error', '')}", flush=True)
            return r
        with ThreadPoolExecutor(max_workers=3) as pool:
            for r in pool.map(go, todo):
                runs[r["topic"]] = r
        for cfg in cfgs:  # Jev summary for every ready topic (also reused ones)
            if os.path.exists(cfg["out_path"]):
                try:
                    runs.setdefault(cfg["topic"]["number"], {})["jev"] = verify_topic(cfg)
                except Exception as e:
                    print(f"   Jev verify {cfg['topic']['number']} skipped: {e}", flush=True)
        old = json.load(open(RUNS, encoding="utf-8")) if os.path.exists(RUNS) else []
        with open(RUNS, "w", encoding="utf-8") as fh:
            json.dump(old + [{"chapter": chapter_id, "date": time.strftime("%Y-%m-%d %H:%M"), "runs": runs}], fh, ensure_ascii=False, indent=1)
    print("manifest:", write_manifest(chapter, cfgs, skipped, runs))
    for num, r in sorted(runs.items()):
        print(f"   {num}: jev={r.get('jev')} usd={r.get('total', {}).get('usd')}")
    if runs:   # the database is the source of truth; files stay as the local copy
        import hashlib
        store_in_db(chapter_id, set(runs), {c["topic"]["number"]: hashlib.md5(c["source_text"].encode("utf-8")).hexdigest() for c in cfgs},
                    publish=False)   # drafts: unreviewed notes never go live; publish with --store-only after review


if __name__ == "__main__":
    main()
