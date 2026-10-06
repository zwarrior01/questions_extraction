"""
Is a chapter's notes a full replacement for the textbook? Two checks no model judges, only code:

  1. keywords: every term the book prints in bold (its own keyword marking; NCERT uses a Demi/Bold font) or
     italics must appear in the notes of the topic it belongs to.
  2. labelled parts: every part labelled in a textbook figure the notes draw must be named in the topic's text and
     linked to that figure ({{fig.part|...}}), so the student reads what each label is.

    python experiments/notes_gen/keyword_check.py <chapter_id>            # report
    python experiments/notes_gen/keyword_check.py <chapter_id> --json     # machine-readable (used by notes_core)

Reads the textbook PDF (local cache) and the chapter's note files; writes nothing.
"""
import json
import os
import re
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
NOTES = os.path.join(ROOT, "frontend", "notes", "data", "chapters")
STOP = {"the", "a", "an", "of", "and", "in", "to", "is", "are", "or", "by", "for", "with", "on", "as", "its", "it", "be", "this",
        "that", "these", "which", "from", "at", "into", "called", "known", "also", "per", "cent", "figure", "table", "fig", "e.g",
        "i.e", "etc", "summary", "exercises", "chapter", "biology", "reprint"}


GREEK = {"α": "alpha", "β": "beta", "γ": "gamma", "δ": "delta", "λ": "lambda", "μ": "mu", "ν": "nu", "π": "pi",
         "ψ": "psi", "ω": "omega", "θ": "theta", "σ": "sigma"}


def norm(s: str) -> str:
    # the book prints "α-particle", a note writes "$\alpha$-particle": both become "alpha-particle"
    s = "".join(GREEK.get(ch, ch) for ch in unicodedata.normalize("NFKD", str(s)).lower())
    s = re.sub(r"\$[^$]*\$", lambda m: re.sub(r"[_^{}\\$]", "", m.group(0)), s)
    s = re.sub(r"\{\{[^|}]*\|", "", s).replace("}}", "")
    s = re.sub(r"(?<=[a-z])-(?=[a-z])", "", s)   # inter-atrial = interatrial
    s = re.sub(r"[^a-z0-9+\- ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def stem(w: str) -> str:
    for suf in ("ies", "es", "s"):
        if len(w) > 4 and w.endswith(suf):
            return w[: -len(suf)] + ("y" if suf == "ies" else "")
    return w


def phrase_in(phrase: str, text: str) -> bool:
    words = [stem(w) for w in norm(phrase).split() if w not in STOP]
    if not words:
        return True
    body = " ".join(stem(w) for w in text.split())
    return all(re.search(rf"\b{re.escape(w)}", body) for w in words)


def book_terms(pdf_path: str) -> list:
    """[(page, term, style)] for runs of bold (Demi/Bold) and italic text, merged along a line."""
    import pdfplumber
    out = []
    with pdfplumber.open(pdf_path) as P:
        for pno, pg in enumerate(P.pages):
            chars = sorted(pg.chars, key=lambda c: (round(c["top"]), c["x0"]))
            run, style, last = "", None, None
            def flush():
                t = re.sub(r"\s+", " ", run).strip(" .,;:()–-")
                if style and len(re.sub(r"[^A-Za-z]", "", t)) >= 3 and not re.match(r"^(\d+(\.\d+)*|Figure|Table|TABLE)\b", t):
                    out.append((pno + 1, t, style))
            for c in chars:
                f = c["fontname"]
                st = "bold" if re.search(r"Demi|Bold|Black", f) else "italic" if re.search(r"Italic|Oblique", f) else None
                gap = last is not None and (abs(c["top"] - last["top"]) > 2 or c["x0"] - last["x1"] > 6)
                if st != style or (gap and st is None):
                    flush()
                    run, style = "", st
                elif gap and st:
                    run += " "
                run += c["text"]
                last = c
            flush()
    return out


_TERMS = {}


def cached_terms(chapter_id: str) -> list:
    """The chapter's bold/italic book terms (headings and captions left out), read once per run."""
    if chapter_id not in _TERMS:
        terms, raw = [], book_terms(chapter_pdf(chapter_id))
        # words of headings (numbered sections, capitalised titles) are structure, not keywords to explain
        heads = set()
        for _, t, _ in raw:
            if re.match(r"^\s*\d+(\.\d+)+", t) or t.isupper() or re.search(r"[A-Z] [A-Z]{3,}", t):
                heads |= {stem(w) for w in norm(t).split()}
        # the unit opener and the chapter's first page (title and contents list) hold no teaching keywords
        start = min([pg for pg, t, st in raw if st == "bold" and "HAPTER" in t] or [0])
        # figure captions (from the Terra figure manifest) are printed bold but are labels, not keywords
        caps = []
        man = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{chapter_id}.json")
        if os.path.exists(man):
            caps = [norm(f.get("caption") or "") for f in json.load(open(man, encoding="utf-8")).get("figures") or []]
        # worked-problem scaffolding ("Problem 1.2", "Solution", "Step 3. Divide each of the mole values …", printed bold
        # over several lines) is structure too: the step heading and its lower-case continuation lines are skipped
        scaffold, prev_scaffold = re.compile(r"^(Solution|Problem|Step\s*\d|Answer|Example)\b", re.I), None
        for pg, t, st in raw:
            if pg <= start:
                continue
            if scaffold.match(t) or (prev_scaffold == pg and st == "bold" and t[:1].islower()):
                prev_scaffold = pg
                continue
            prev_scaffold = None
            if any(norm(t) and norm(t) in c for c in caps):
                continue
            if t.strip().endswith("?") or {stem(w) for w in norm(t).split() if w not in STOP} <= heads:
                continue
            if t not in terms and len(t) <= 60 and not t.isupper() and not re.search(r"\d+\.\d+|SUMMARY|EXERCISES|Chapter", t):
                terms.append(t)
        _TERMS[chapter_id] = terms
    return _TERMS[chapter_id]


def chapter_pdf(chapter_id: str) -> str:
    from experiments.notes_gen import notes_core  # noqa: F401  (loads .env)
    from backend.services.supabase_service import get_supabase_client
    url = get_supabase_client().table("chapters").select("textbook_url").eq("id", chapter_id).execute().data[0]["textbook_url"]
    m = re.search(r"/d/([\w-]+)|id=([\w-]+)", url or "")
    return os.path.join(ROOT, "backend", "data", f"{m.group(1) or m.group(2)}.pdf")


def note_text(note: dict) -> str:
    import verify_notes as v
    return norm(" ".join(v.flatten(b) for _, b in v.blocks_of(note)) + " " + " ".join(note.get("recap") or []))


def labelled_parts(note: dict) -> list:
    """[(fig_id, part, label text, linked?, named?)] for textbook figures in the note."""
    figs = [b for _, b in __import__("verify_notes").blocks_of(note) if b.get("type") == "figure" and b.get("tool") == "anatomy"]
    if not figs:
        return []
    res = subprocess.run(["node", os.path.join(HERE, "figtools.js"), "parts", "-"], input=json.dumps({"subtopics": [{"blocks": figs}]}),
                         capture_output=True, text=True, encoding="utf-8")
    parts = json.loads(res.stdout or "{}")
    raw, text = json.dumps(note, ensure_ascii=False), note_text(note)
    out = []
    for blk in parts.values():
        for fig, ps in blk.items():
            for part, names in ps.items():
                if len(names) < 2:   # drawn but not labelled: nothing for the reader to look up
                    continue
                label = names[-1]
                linked = f"{{{{{fig}.{part}|" in raw
                out.append((fig, part, label, linked, phrase_in(label, text)))
    return out


def check(chapter_id: str) -> dict:
    folder = os.path.join(NOTES, chapter_id)
    manifest = json.load(open(os.path.join(folder, "manifest.json"), encoding="utf-8"))
    notes = {t["number"]: json.load(open(os.path.join(folder, t["file"]), encoding="utf-8")) for t in manifest["topics"] if t.get("status") == "ready"}
    all_text = " ".join(note_text(n) for n in notes.values())
    seen, missing = set(), []
    for page, term, style in book_terms(chapter_pdf(chapter_id)):
        key = norm(term)
        if key in seen or len(key) < 3:
            continue
        seen.add(key)
        if not phrase_in(term, all_text):
            missing.append({"page": page, "term": term, "style": style})
    parts = {num: [p for p in labelled_parts(n) if not p[3]] for num, n in notes.items()}   # explained = its word links to it
    return {"keywords_checked": len(seen), "missing_keywords": missing,
            "labelled_parts_unexplained": {k: [{"figure": f, "part": p, "label": l, "linked": li, "named": na} for f, p, l, li, na in v]
                                           for k, v in parts.items() if v}}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    r = check(sys.argv[1])
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False))
        return
    print(f"{r['keywords_checked']} book keywords checked; {len(r['missing_keywords'])} missing from the notes")
    for m in r["missing_keywords"]:
        print(f"   p{m['page']:<3} {m['style']:6} {m['term']}")
    for num, ps in r["labelled_parts_unexplained"].items():
        for p in ps:
            print(f"   {num} label not explained: {p['label']!r} ({p['figure']}.{p['part']}; linked={p['linked']}, named={p['named']})")


if __name__ == "__main__":
    main()
