"""
Textbook-first chapter outline: the book decides what a chapter contains; the database is checked against it.

build_outline(): code only, 0 tokens. Finds the chapter's own contents list (a run of consecutive numbered lines),
then each listed section in the body by number AND title, so exercises ("4.1 Give the magnitude...") and equation
numbers never pass for headings. Sections listed with no body (2.5 Relative velocity in the rationalised book) are
"heading-only".
completeness(): two independent readings (contents list vs every heading-looking line in the body) must agree
before anything (chunks, subtopics, notes) is built on the topic list.
reconcile(): book sections vs DB topics: matched / book-only / not-in-book / custom.
outline_chunks(): embedding chunks cut inside sections, so every chunk carries its section's topic by position.
"""

import bisect
import re

from backend.services.pdf_text import repair_pdf_text as repair_text

NUMBERED = re.compile(r"(?m)^[ \t]*(\d{1,2})\.(\d{1,2})(?:\.(\d{1,2}))?(?![\d.])[ \t]*(\S.*)$")
END_MARK = re.compile(r"(?m)^[ \t]*(SUMMARY|EXERCISES|POINTS TO PONDER)[ \t]*$")
TOC_TAIL = re.compile(r"(?i)^(summary|points to ponder|exercises?|appendix|additional exercises)\b")
NOT_HEADING = re.compile(r"(?i)^(example|fig|figure|table|eq)\b")
STOP = {"the", "of", "and", "a", "an", "in", "on", "for", "to", "its", "with"}


def norm(s: str) -> str:
    """Letters only, lower case: 'KINEMA TIC E QUATIONS' == 'Kinematic equations', 'KEPLER’S' == "Kepler's"."""
    return re.sub(r"[^a-z]", "", s.lower())


def words(s: str) -> set:
    return {w for w in re.findall(r"[a-z]{3,}", s.lower()) if w not in STOP}


def _num(m) -> str:
    return ".".join(g for g in m.group(1, 2, 3) if g)


def _key(num: str) -> list:
    return [int(x) for x in num.split(".")]


def chapter_number(text: str, hint=None) -> int:
    firsts = [int(m.group(1)) for m in NUMBERED.finditer(text) if not m.group(3)]
    if hint and firsts.count(int(hint)) >= 3:
        return int(hint)
    return max(set(firsts), key=firsts.count) if firsts else 0


def contents_list(text: str, chap: int) -> tuple:
    """The chapter's own contents box: the longest run of x.y lines that follow each other closely.
    Returns ([{number, title}], start, end) or ([], -1, -1)."""
    # the contents box comes before the chapter's SUMMARY / EXERCISES: numbered exercises after them are a longer
    # run of x.y lines and must not be taken for it (clean transcriptions put each exercise on one line)
    end_mark = END_MARK.search(text)
    cands = [m for m in NUMBERED.finditer(text, 0, end_mark.start() if end_mark else len(text))
             if int(m.group(1)) == chap and not m.group(3)]
    best, run = [], []
    for m in cands:
        if run and (m.start() - run[-1].end() > 90 or _key(_num(m)) <= _key(_num(run[-1]))):
            best, run = (run if len(run) > len(best) else best), []
        run.append(m)
    best = run if len(run) > len(best) else best
    # short chapters list only two sections (The Living World: 1.1, 1.2); accept that when it starts at x.1
    if len(best) < 3 and not (len(best) == 2 and _num(best[0]) == f"{chap}.1"):
        return [], -1, -1
    entries = []
    for i, m in enumerate(best):
        title = m.group(4).strip()
        # wrapped titles: "2.2 Instantaneous velocity and" / "speed", "10.3 Significance of" / "Mitosis"
        nxt = best[i + 1].start() if i + 1 < len(best) else m.end() + 120
        for line in text[m.end():nxt].splitlines()[1:3]:
            line = line.strip()
            joins = re.search(r"\b(of|and|for|the|in|on|to|with|between)$", title, re.I)
            if not line or TOC_TAIL.match(line) or NUMBERED.match(line) or len(line) > 45 or not (line[0].islower() or joins):
                break
            title += " " + line
        entries.append({"number": _num(m), "title": title})
    end = best[-1].end()
    for line in text[end:end + 120].splitlines()[1:6]:   # the "Summary / Points to ponder / Exercises" lines
        if not TOC_TAIL.match(line.strip()):
            break
        end += len(line) + 1
    return entries, best[0].start(), end


def _heading_like(title: str) -> bool:
    t = title.strip()
    letters = re.sub(r"[^A-Za-z]", "", t)
    if not letters or NOT_HEADING.match(t) or len(t) > 80:
        return False
    return sum(c.isupper() for c in letters) / len(letters) > 0.6 or (t[0].isupper() and not re.search(r"[.?:;]$", t))


def find_body_heading(text: str, number: str, title: str, skip: tuple, after: int = 0):
    """First line after `after` that starts with `number` and whose title agrees with the contents list."""
    want = norm(title)[:14]
    for m in NUMBERED.finditer(text, after):
        if _num(m) != number or skip[0] <= m.start() < skip[1]:
            continue
        got = norm(m.group(4) + " " + text[m.end():m.end() + 80])
        if want and (got.startswith(want) or want.startswith(norm(m.group(4))[:14]) and len(norm(m.group(4))) >= 6):
            return m
    return None


def build_outline(text: str, chap_hint=None) -> dict:
    text, repaired = repair_text(text)
    chap = chapter_number(text, chap_hint)
    toc, t0, t1 = contents_list(text, chap)
    skip = (t0, t1) if t0 >= 0 else (-1, -1)
    found = []
    if toc:
        pos = 0
        for e in toc:
            m = find_body_heading(text, e["number"], e["title"], skip, pos) or find_body_heading(text, e["number"], e["title"], skip)
            found.append((e, m))
            if m:
                pos = m.end()
    else:   # no contents box in the extracted text: consecutive heading-like x.y lines
        last = [chap, 0]
        for m in NUMBERED.finditer(text):
            if m.group(3) or int(m.group(1)) != chap or not _heading_like(m.group(4)):
                continue
            if _key(_num(m)) > last and _key(_num(m))[1] <= last[1] + 2:
                title = m.group(4).strip()
                cont = text[m.end():m.end() + 60].splitlines()[1:2]
                if cont and cont[0].strip().isupper() and len(cont[0].strip()) < 40 and title.isupper():
                    title += " " + cont[0].strip()   # "1.2 TAXONOMIC" / "CATEGORIES"
                found.append(({"number": _num(m), "title": title}, m))
                last = _key(_num(m))
    starts = sorted(m.start() for _, m in found if m)
    first_end = [e.start() for e in END_MARK.finditer(text) if not starts or e.start() > starts[-1]]
    body_end = first_end[0] if first_end else len(text)
    sections = []
    for e, m in found:
        s = {"number": e["number"], "title": e["title"], "status": "heading-only", "start": None, "end": None, "chars": 0,
             "subsections": []}
        if m:
            nxt = [p for p in starts if p > m.start()] + [body_end]
            s.update(start=m.start(), end=nxt[0], chars=nxt[0] - m.start())
            s["status"] = "ok" if s["chars"] > 300 else "heading-only"
            for sm in NUMBERED.finditer(text, m.end(), nxt[0]):
                if sm.group(3) and _num(sm).startswith(e["number"] + ".") and _heading_like(sm.group(4)):
                    s["subsections"].append({"number": _num(sm), "title": sm.group(4).strip()})
        sections.append(s)
    pre_end = min([s["start"] for s in sections if s["start"] is not None] or [0])
    preface = text[t1 if 0 <= t1 < pre_end else 0:pre_end].strip()
    return {"chapter_number": chap, "repaired_chars": repaired, "contents_list": bool(toc),
            "preface_chars": len(preface) if len(preface) > 300 else 0, "body_end": body_end,
            "sections": sections, "_text": text, "_preface": preface if len(preface) > 300 else "", "_toc_end": max(t1, 0)}


def completeness(outline: dict, quality: dict = None) -> dict:
    """Are the topics complete and right, BEFORE anything is built on them? Two independent readings must agree:
    A = the chapter's contents list, B = every heading-looking "x.y Title" line in the body. Blockers stop subtopics
    and notes; warnings are listed for a human look."""
    text, chap, secs = outline["_text"], outline["chapter_number"], outline["sections"]
    blockers, warnings, checks = [], [], {}
    q = quality or {}
    checks["text_readable"] = q.get("ok", True)
    if q and not q.get("ok"):
        blockers.append("text is not readable: " + "; ".join(q.get("problems") or []))
    if q.get("empty_pages"):
        warnings.append(f"pages {q['empty_pages']} have almost no text (scanned image or full-page figure?); "
                        "a section on them would be invisible")
    checks["contents_list"] = outline["contents_list"]
    if not outline["contents_list"]:
        warnings.append("no contents list in the text: only one reading (body headings) was possible")
    # B: independent body scan
    lo = outline.get("_toc_end", 0)
    body_heads = {}
    for m in NUMBERED.finditer(text, max(0, lo), outline["body_end"]):
        if not m.group(3) and int(m.group(1)) == chap and _heading_like(m.group(4)) and len(norm(m.group(4))) >= 4:
            body_heads.setdefault(_num(m), m.group(4).strip())
    listed = {s["number"] for s in secs}
    unlisted = sorted(set(body_heads) - listed, key=_key)
    checks["unlisted_headings"] = [f"{n} {body_heads[n]}" for n in unlisted]
    for n in unlisted:
        blockers.append(f"heading '{n} {body_heads[n][:50]}' is in the body but not in the outline: a topic may be missing")
    nums = sorted((_key(s["number"])[1] for s in secs))
    gaps = [f"{chap}.{i}" for i in range(1, (nums[-1] if nums else 0) + 1) if i not in nums]
    checks["numbering_gaps"] = gaps
    if gaps:
        blockers.append(f"section numbers jump: {gaps} not found anywhere")
    for s in secs:
        if s["status"] != "ok":
            if s["number"] in body_heads:
                blockers.append(f"{s['number']} is listed and a heading with that number exists, but its text was not found")
            else:
                warnings.append(f"{s['number']} {s['title']}: listed in the contents but has no text in the book (removed from syllabus?)")
    located = [s for s in secs if s["start"] is not None]
    if not located:
        blockers.append("no section headings were found in the text")
    in_order = all(a["start"] < b["start"] for a, b in zip(located, located[1:]))
    checks["in_order"] = in_order
    if not in_order:
        blockers.append("sections were found out of order in the body")
    body = sum(s["chars"] for s in located) or 1
    for s in located:
        if len(located) >= 5 and s["chars"] / body > 0.4:
            warnings.append(f"{s['number']} holds {s['chars'] / body:.0%} of the chapter: check for a missed heading inside it")
    checks["summary_found"] = outline["body_end"] < len(text)
    if not checks["summary_found"]:
        warnings.append("no SUMMARY/EXERCISES heading found: the last section may include the exercises")
    confidence = "high" if outline["contents_list"] and not warnings else "medium"
    return {"complete": not blockers, "confidence": confidence if not blockers else "low",
            "blockers": blockers, "warnings": warnings, "checks": checks}


def section_text(outline: dict, number: str) -> str:
    s = next((s for s in outline["sections"] if s["number"] == number), None)
    if not s or s["start"] is None:
        return ""
    body = outline["_text"][s["start"]:s["end"]].strip()
    first = next(x for x in outline["sections"] if x["start"] is not None)
    if s is first and outline.get("_preface"):   # chapter opening text before the first heading (biology books)
        body = outline["_preface"] + "\n\n" + body
    return body


def reconcile(outline: dict, taxonomy: list) -> dict:
    numbered, custom = {}, []
    for t in taxonomy:
        # the section_number column (set when a topic is linked to the book) wins over a number in the name
        m = re.match(r"(\d{1,2}\.\d{1,2})\s+(.*)", t.get("name") or "")
        num = (t.get("section_number") or "").strip() or (m.group(1) if m else None)
        (numbered.__setitem__(num, t) if num else custom.append(t))
    book = {s["number"]: s for s in outline["sections"]}
    rows = []
    for s in outline["sections"]:
        t = numbered.get(s["number"])
        row = {"number": s["number"], "title": s["title"], "book": s["status"], "chars": s["chars"],
               "book_subsections": [x["number"] + " " + x["title"] for x in s["subsections"]]}
        if s["status"] != "ok":
            row["status"] = "not-in-book" if t else "heading-only"
        elif t:
            row["status"] = "matched"
        else:
            row["status"] = "book-only"
        if t:
            sim = len(words(s["title"]) & words(t["name"])) / max(1, len(words(s["title"])))
            row["db_topic"] = {"id": t["id"], "name": t["name"], "subtopics": len(t.get("subtopics") or []),
                               **({"title_mismatch": True} if sim < 0.5 else {})}
        rows.append(row)
    for num, t in numbered.items():
        if num not in book:
            rows.append({"number": num, "title": t["name"], "status": "not-in-book", "book": "absent",
                         "db_topic": {"id": t["id"], "name": t["name"], "subtopics": len(t.get("subtopics") or [])}})
    text = outline["_text"]
    for t in custom:   # unnumbered topics (video pipeline, hand-made): which book section do they resemble?
        tw = words(t["name"] + " " + " ".join(s["name"] for s in t.get("subtopics") or []))
        scores = []
        for s in outline["sections"]:
            if s["status"] != "ok":
                continue
            sw = words(s["title"]) | words(text[s["start"]:s["start"] + 2500])
            scores.append((len(tw & words(s["title"])) * 3 + len(tw & sw), s["number"]))
        best = max(scores) if scores else (0, None)
        rows.append({"number": None, "title": t["name"], "status": "custom",
                     "db_topic": {"id": t["id"], "name": t["name"], "subtopics": len(t.get("subtopics") or [])},
                     "resembles": best[1] if best[0] >= 3 else None})
        if best[0] >= 3:
            r = next(r for r in rows if r["number"] == best[1])
            r.setdefault("custom_topics_like_this", []).append(t["name"])
    rows.sort(key=lambda r: (r["number"] is None, _key(r["number"]) if r["number"] else [0]))
    return {"rows": rows, "counts": {k: sum(r["status"] == k for r in rows)
                                     for k in ("matched", "book-only", "not-in-book", "heading-only", "custom")}}


def outline_chunks(pages: list, outline: dict, rows: list, size: int = 1000, overlap: int = 150) -> list:
    """Embedding chunks cut inside sections, each carrying its section's DB topic by position (no heading guessing).
    pages: the text per page that was joined with "\n\n" to build the outline; rows: reconcile()["rows"].
    Text before the first section (chapter opening, contents box) goes with the first section; summary, points to
    ponder and exercises stay chapter-level (topic None), as before."""
    text = outline["_text"]
    starts, pos = [], 0
    for p in pages:
        starts.append(pos)
        pos += len(p) + 2

    def page_of(offset: int) -> int:
        return max(1, bisect.bisect_right(starts, offset))

    topic_of = {r["number"]: (r.get("db_topic") or {}).get("id") for r in rows if r.get("status") == "matched"}
    located = [s for s in outline["sections"] if s["start"] is not None]
    if not located:
        return []
    spans = [(0, located[0]["start"], located[0])]
    spans += [(s["start"], s["end"], s) for s in located]
    spans.append((outline["body_end"], len(text), None))
    chunks = []
    for lo, hi, sec in spans:
        at = lo
        while at < hi:
            end = min(hi, at + size)
            if end < hi:   # end on a word boundary
                cut = text.rfind(" ", at + size // 2, end)
                end = cut if cut > 0 else end
            body = re.sub(r"\s+", " ", text[at:end]).strip()
            if len(body) > 80:
                chunks.append({"chunk_index": len(chunks), "chunk_text": body, "text": body,
                               "section_title": f"{sec['number']} {sec['title']}" if sec else "Summary / Exercises",
                               "section_number": sec["number"] if sec else None,
                               "page_number": page_of(at), "page_end": page_of(max(at, end - 1)),
                               "topic_id": topic_of.get(sec["number"]) if sec else None, "subtopic_id": None})
            if end >= hi:
                break
            at = max(at + 1, end - overlap)
    return chunks
