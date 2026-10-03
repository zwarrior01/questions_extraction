"""Figure bank: one JSON file per chapter in frontend/notes/data/figures/, shown on figures/gallery.html.

A chapter's bank holds
  * textbook figures (origin "textbook"): every figure and table of the NCERT chapter, rebuilt with a figure tool
    (written by hand or by a model, then checked here), and
  * figures beyond the book (origin "extra"): instruments and ideas the chapter needs but does not draw, and
  * figures used in that chapter's notes (origin "notes"), collected from frontend/notes/data/chapters/<id>/*.note.json.

Every figure is {id, book_ref, title, caption, section, topic_id, subtopic_id, tool, params, status}. Notes and
questions refer to a figure by id and draw it with QXFigures.render(tool, params), so the bank stores values, not SVG.

    python experiments/notes_gen/figure_bank.py            # all chapters: collect notes figures, check, write index
    python experiments/notes_gen/figure_bank.py <chapter>  # one chapter

Chapter names, class and subject come from the database (read only). Nothing is written to the database.
"""
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
NOTES = os.path.join(ROOT, "frontend", "notes", "data", "chapters")
BANK = os.path.join(ROOT, "frontend", "notes", "data", "figures")
FIGTOOLS = os.path.join(ROOT, "experiments", "notes_gen", "figtools.js")
SCHEMA = "qx-figure-bank/1"
# the database files biology chapters under their NCERT unit; the gallery groups them under Biology
BIOLOGY_UNITS = {"Human Physiology", "Plant Physiology", "Diversity in the Living World", "Structural Organisation in Plants and Animals",
                 "Structural Organisation", "Cell: Structure and Functions", "Biology", "Botany", "Zoology"}


BIO = {u.lower() for u in BIOLOGY_UNITS}


def chapter_meta(chapter_id: str) -> dict:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    from backend.services.supabase_service import get_supabase_client
    sb = get_supabase_client()
    ch = (sb.table("chapters").select("id,name,sequence_order,subject_id").eq("id", chapter_id).execute().data or [{}])[0]
    sub = (sb.table("subjects").select("name,category,class_id").eq("id", ch.get("subject_id")).execute().data or [{}])[0] if ch.get("subject_id") else {}
    cls = (sb.table("classes").select("name").eq("id", sub.get("class_id")).execute().data or [{}])[0] if sub.get("class_id") else {}
    name = ch.get("name") or chapter_id
    num = ch.get("sequence_order")
    # "14: Breathing and …" → "Breathing and …"; "MOTION IN A STRAIGHT LINE" → "Motion in a Straight Line"
    name = name.split(":", 1)[1].strip() if ":" in name and name.split(":", 1)[0].strip().isdigit() else name
    name = re.sub(r"^\s*\d+\.\s+", "", name)   # "1. The Living World" → "The Living World"
    small = {"a", "an", "and", "in", "of", "the", "on", "to", "for"}
    if name.isupper():
        name = " ".join(w.lower() if i and w.lower() in small else w.capitalize() for i, w in enumerate(name.split()))
    else:   # "Laws Of Motion" → "Laws of Motion"
        name = " ".join(w.lower() if i and w.lower() in small else w for i, w in enumerate(name.split()))
    subject = sub.get("name") or ""
    return {"chapter": name, "chapter_number": num, "class": cls.get("name") or "",
            "subject": "Biology" if subject.lower() in BIO else subject,
            "unit": subject.title() if subject.lower() in BIO and subject.lower() != "biology" else None}


def notes_figures(chapter_id: str, bank_figures: list = ()) -> list:
    """Figure blocks inside the chapter's notes, one bank entry per distinct figure (same tool + values = same figure).
    A note figure that is a bank figure used as it is (same id, tool and values) is not added again; one with changed
    values (an upgrade in the notes) is."""
    out, seen = [], {}
    for f in bank_figures:
        if f.get("origin") != "notes":
            seen[json.dumps([f["tool"], f.get("params") or {}], sort_keys=True)] = {"used_in": []}
    for path in sorted(glob.glob(os.path.join(NOTES, chapter_id, "*.note.json"))):
        topic = os.path.basename(path).split(".note.json")[0]
        note = json.load(open(path, encoding="utf-8"))
        blocks = [*(note.get("intro") or []), *[b for s in note.get("subtopics") or [] for b in s.get("blocks") or []]]
        for b in blocks:
            if b.get("type") != "figure" or not b.get("tool"):
                continue
            sig = json.dumps([b["tool"], b.get("params") or {}], sort_keys=True)
            if sig in seen:
                seen[sig]["used_in"].append(topic)
                continue
            fig = {"id": f"notes-{chapter_id[:8]}-{b.get('fig_id') or b.get('id')}", "origin": "notes",
                   "title": (b.get("caption") or b["tool"]).split(". ")[0][:90], "caption": b.get("caption") or "",
                   "section": topic, "tool": b["tool"], "params": b.get("params") or {}, "used_in": [topic]}
            seen[sig] = fig
            out.append(fig)
    return out


def check(bank_path: str) -> dict:
    res = subprocess.run(["node", FIGTOOLS, "checkbank", bank_path], capture_output=True, text=True, encoding="utf-8")
    if res.returncode:
        raise RuntimeError(res.stderr.strip())
    return {r["id"]: r["errors"] for r in json.loads(res.stdout)}


def build(chapter_id: str) -> dict:
    path = os.path.join(BANK, f"{chapter_id}.json")
    bank = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"schema": SCHEMA, "chapter_id": chapter_id, "figures": []}
    meta = chapter_meta(chapter_id)
    for k, v in meta.items():   # an authored value (e.g. subject/unit) wins over the database's
        bank.setdefault(k, v)
    kept = [f for f in bank.get("figures") or [] if f.get("origin") != "notes"]
    bank["figures"] = kept + notes_figures(chapter_id, kept)
    os.makedirs(BANK, exist_ok=True)
    tmp = path + ".tmp"
    json.dump(bank, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    errors = check(tmp)
    for f in bank["figures"]:
        f["status"] = "error" if errors.get(f["id"]) else (f.get("status") if f.get("status") not in (None, "error") else "checked")
        if errors.get(f["id"]):
            f["errors"] = errors[f["id"]]
        else:
            f.pop("errors", None)
    json.dump(bank, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    os.remove(tmp)
    return bank


def write_index(banks: list) -> str:
    rows = []
    for b in banks:
        figs = b.get("figures") or []
        rows.append({"chapter_id": b["chapter_id"], "chapter": b.get("chapter"), "chapter_number": b.get("chapter_number"),
                     "class": b.get("class"), "subject": b.get("subject"), "unit": b.get("unit"), "book": b.get("book"),
                     "file": f"{b['chapter_id']}.json", "textbook": sum(f.get("origin") == "textbook" for f in figs),
                     "notes": sum(f.get("origin") == "notes" for f in figs),
                     "extra": sum(f.get("origin") == "extra" for f in figs), "errors": sum(f.get("status") == "error" for f in figs)})
    rows.sort(key=lambda r: (r["class"] or "", r["subject"] or "", r["chapter_number"] or 0))
    path = os.path.join(BANK, "index.json")
    json.dump({"schema": SCHEMA, "chapters": rows}, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return path


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    ids = args or sorted({os.path.basename(p) for p in glob.glob(os.path.join(NOTES, "*")) if os.path.isdir(p)}
                         | {os.path.basename(p)[:-5] for p in glob.glob(os.path.join(BANK, "*.json")) if not p.endswith("index.json")})
    built = [build(cid) for cid in ids]
    others = [json.load(open(p, encoding="utf-8")) for p in glob.glob(os.path.join(BANK, "*.json"))
              if not p.endswith("index.json") and os.path.basename(p)[:-5] not in ids]
    print("index:", write_index(built + others))
    for b in built:
        figs = b["figures"]
        bad = [f["id"] for f in figs if f.get("status") == "error"]
        print(f"  {b.get('class')} · {b.get('subject')} · ch {b.get('chapter_number')} {b.get('chapter')}: "
              f"{sum(f['origin'] == 'textbook' for f in figs)} textbook, {sum(f['origin'] == 'extra' for f in figs)} beyond the book, "
              f"{sum(f['origin'] == 'notes' for f in figs)} from notes"
              + (f", ERRORS: {bad}" if bad else ", all checked"))
