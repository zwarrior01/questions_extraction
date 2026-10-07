"""
Terra textbook path: chapter PDF -> exact page text -> topic/subtopic chunks -> figures -> embeddings, in one run.
Main path while GPT Terra tokens are free; the classic path (textbook_service.embed_and_store_textbook_chunks_supabase,
table textbook_chunks) is untouched and stays available.

Steps (tested on Class 11 Physics Gravitation and Rotation, 2026-10-05; see experiments/terra_extract/):
 1. Pages: Terra copies each page exactly (the 1-page PDF + the page image, pages in parallel) and writes a marker
    line where a topic or subtopic starts: @@T 7.3@@ / @@S 7.3-S2@@ (keys from the chapter's DB list) or
    @@T NEW: ...@@ / @@S NEW: ...@@. Bold stays **bold** (NCERT bolds its key terms). Code gates every page (length
    vs the PDF's text layer, refusals, unknown keys) and retries; a page that still fails falls back to the text
    layer and is flagged.
 1b. Align: NEW markers (all of them when the chapter's topics have no section numbers) -> Terra, text only, matches
    the app's topics/subtopics to the book's numbered headings and every NEW marker to one of them (or NONE / INTRO);
    code checks the answers, saves the numbers, keeps the copy with the questions when a topic is duplicated.
 2. Walk: text before a page's first marker continues the previous page's subtopic.
 3. Gap fill: an existing subtopic of a section that got no text (Terra under-marks while copying) -> Terra, text
    only, that section only, copies the words where it starts; code finds them and splits there.
 4. New topics/subtopics: near-duplicate names merged by code (never two different book numbers / letter labels),
    decided by Muse, every decision validated by code, then created in topics/subtopics (source = 'textbook',
    anchor_text, section_number; names in the app's style, numbered only when the subject's topics are) and linked.
 5. Chunks: one per subtopic span (long spans split at paragraph ends, equations never split), exact pages,
    formulas copied from the LaTeX, key terms = bold words, figure labels. Every chunk of a topic gets a subtopic:
    lead-ins join the next subtopic; a section without sub-headings gets one subtopic named like the topic.
 6. Figures: generous crops (for drawing SVGs), stored in bucket textbook-figures + table textbook_figures.
 7. Embeddings (text-embedding-3-small) computed before the chunks are written, so a stored run is complete.
Tables: textbook_pages, textbook_taxonomy_proposals, textbook_chunks_terra (every run has its own run_id; nothing
is deleted; readers use the latest run of a chapter), textbook_figures.
"""

import base64
import difflib
import io
import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Dict, List, Optional, Tuple

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "terra")
BUCKET = "textbook-figures"
SCALE = 2                 # page render scale (figure boxes are mapped onto this image)
TRIES = 3                 # Terra attempts per page
MIN_RATIO = 0.85          # a page shorter than this share of its PDF text layer is cut off / skipped a column
PARALLEL = int(os.getenv("TERRA_PARALLEL", "6"))
MAX_CHUNK = 2500          # characters; longer subtopic spans are split at paragraph ends
SIMILAR = 0.6             # word overlap at which two NEW names in one section are the same proposal
MARGIN = 0.05             # figure crop margin, share of the page width
MARK = "@@"

MARKER = re.compile(r"^@@([TS])\s+(.+?)@@\s*$")
PAGE_LINE = re.compile(r"^<<<PAGE (\d+)>>>$")
END_HEAD = re.compile(r"(?i)^##\s+\**\s*(SUMMARY|POINTS TO PONDER|EXERCISES|ADDITIONAL EXERCISES)\b")
SUBHEAD_NEW = re.compile(r"(?i)^NEW:\s*\d{1,2}\.\d{1,2}\.\d")
BOOK_HEAD = re.compile(r"^#{2,3}\s+\**\s*(\d{1,2}\.\d{1,2}(?:\.\d{1,2})?)\b\.?\s*(.*?)\**\s*$")   # "## 1.3 TITLE" / "### 1.3.4 Title"
SECTION_HEAD = re.compile(r"^##\s+\**\s*(\d{1,2}\.\d{1,2})(?![.\d])")      # "## 6.10 ..." or "## **6.10 ...**"
REFUSAL = re.compile(r"(?i)\b(sorry|i can.?t|i cannot|unable to) (provide|transcribe|help)")
DISPLAY = re.compile(r"\$\$([^$]+)\$\$[ \t]*(?:\(\s*(\d+\.\d+[a-z]?)\s*\))?")
INLINE = re.compile(r"(?<!\$)\$([^$\n]*=[^$\n]*)\$(?!\$)")
BOLD = re.compile(r"\*\*([^*\n]{2,80})\*\*")
NOT_TERM = re.compile(r"(?i)^(example|answer|fig|figure|table|solution|note)\b")
FIGREF = re.compile(r"(?i)\bfig(?:ure)?s?\.?\s*(\d+\.\d+)\s*(\([a-z]\))?")

PAGE_PROMPT = """The attached PDF is page {n} of an NCERT textbook chapter ({chapter}); the image is the same page.
Transcribe the page EXACTLY, word for word, in reading order (left column fully, then right column). This is a
transcription, NOT a summary: do not shorten, skip, reword, correct, merge or add anything. Every sentence, example,
boxed note, table row, caption and exercise must appear, and every step of every derivation exactly as printed.
- Before the text write the line <<<PAGE {n}>>>.
- Numbered headings as "## 7.3 TITLE", sub-headings "### 7.3.1 Title"; SUMMARY, POINTS TO PONDER, EXERCISES as "## ...".
- Words printed in bold stay bold: **word**. Do not add bold anywhere else.
- All mathematics in LaTeX between $...$; display equations between $$...$$ followed by the printed equation number,
  e.g. $$F = G\\frac{{m_1 m_2}}{{r^2}}$$ (7.5). Keep primes, hats, subscripts, powers and signs exactly as printed.
  Bold vector letters as \\mathbf{{r}}.
- Figures: a line [Figure 7.1: caption text] where the caption is printed. Do not transcribe labels inside figures here.
- Tables as markdown tables, every row. Skip only the running header/footer (chapter name, page number, "Reprint 2026-27").

TOPIC AND SUBTOPIC MARKERS. On a line of its own, write a marker where a topic or a subtopic STARTS on this page:
  @@T <topic key>@@     before the heading of a topic (section) below, e.g. @@T 7.3@@
  @@S <subtopic key>@@  where the text of a subtopic below starts, e.g. @@S 7.3-S2@@
Use the keys of this chapter's list:
{taxonomy}
If a section on this page is not in the list write @@T NEW: <section number and title>@@. If a passage teaches
something none of its section's subtopics covers, write @@S NEW: <short subtopic name>@@ - only for a distinct idea a
student would study on its own, never for a worked example, a figure or a single sentence (those belong to the
subtopic they illustrate). Only a section numbered like 7.3 is a topic: a numbered sub-heading like 7.3.1 is a
subtopic (@@S ...), and a numbered list item ("1.", "(i)") is never a marker. Do NOT repeat the marker of a topic/subtopic that simply continues from the previous page:
text before the first marker on a page is taken as continuing the previous page. Markers never change the text.
No markers inside SUMMARY / POINTS TO PONDER / EXERCISES.

After the transcription write the line <<<FIGURES>>> and then a JSON list of every figure / diagram / photo / graph
on the page (not tables): [{{"label": "Fig. 7.5", "caption": "caption without the label", "box": [x0, y0, x1, y1],
"inner_labels": ["text written inside the drawing"]}}], box enclosing the whole drawing with all its labels (be
generous), 0-1000 scale of the image. Write [] if there is none."""

FILL_PROMPT = """Below is the exact text of section {section} of the NCERT chapter "{chapter}", already split into
passages by subtopic. These subtopics of the section got NO passage, but may still be taught in it:
{missing}
All subtopics of the section, in the order the book should teach them:
{all_subs}

For each missing subtopic, find where the book STARTS teaching it and copy the first 8-12 words of that sentence
EXACTLY as they appear in the text below (same words, same order; skip LaTeX). Write null if the section really does
not teach it. Use the keys listed above. Return only JSON: {{"starts": [{{"key": "<missing subtopic key>", "first_words": "..." or null}}]}}

TEXT OF SECTION {section}:
{text}"""

REVIEW_PROMPT = """You review proposed NEW topics and subtopics for the NCERT chapter "{chapter}" before they are added
to a study app's syllabus tree. A proposal comes from the book's own text, but the transcriber may over-split
(a worked example, a figure or one paragraph is not a subtopic) or duplicate an existing subtopic under another name.

For every proposal choose ONE decision:
- "create": a distinct idea a student would study on its own, not covered by any existing subtopic of that section.
  Give "final_name": short, clear, Title Case, no numbering.
- "merge_existing": it is the same idea as an existing subtopic of the SAME section; give "into": that subtopic's key.
- "merge_proposal": it duplicates another proposal of the same section; give "into": that proposal's id (the other
  one must be decided "create").
- "reject": too small / an example / not a subtopic; give "into": the existing subtopic key of the same section its
  text belongs to.
A topic proposal ("kind": "topic") is a printed book section missing from the list: decide "create" (with
"final_name" = the section's title, no number) unless an existing topic clearly is the same section ("merge_existing" with its key).

SECTIONS (existing subtopics with keys) AND PROPOSALS:
{sections}

Return only JSON: {{"decisions": [{{"id": "P1", "decision": "create", "final_name": "...", "into": null, "reason": "..."}}]}}"""


class TerraRunError(RuntimeError):
    """The run cannot produce trustworthy chunks (nothing is written past the pages)."""


# ======================================================================================================== helpers
def _sb():
    from backend.services.supabase_service import get_supabase_client
    return get_supabase_client()   # the shared client


def _models() -> Tuple[str, str]:
    from backend.services.model_registry import get_task_model
    return get_task_model("textbook_terra"), get_task_model("taxonomy_review")


def _json(text: str) -> Dict[str, Any]:
    from backend.services.chunk_verification import _parse_json
    return _parse_json(text or "") or {}


def page_len(s: str) -> int:
    return len(re.sub(r"\s|\$|<<<PAGE \d+>>>", "", s or ""))


def strip_marks(text: str) -> str:
    return "\n".join(l for l in text.splitlines() if not MARKER.match(l.strip()))


def label_key(label) -> str:
    """'Fig. 7.8(a)' / 'Figure 7.8 (a)' -> 'Fig. 7.8 (a)': one spelling, so textbook_chunks_terra.figures joins."""
    m = re.match(r"(?i)\s*fig(?:ure)?\.?\s*(\d+\.\d+)\s*(\([a-z]\))?", str(label or ""))
    return f"Fig. {m.group(1)}" + (f" {m.group(2).lower()}" if m.group(2) else "") if m else str(label or "").strip()


def fig_key(label) -> str:
    """One key for a figure label wherever it is written: 'Fig. 2.9', 'Fig.2.9', 'Figure 2.9 (a)' -> 'fig.2.9(a)'."""
    return re.sub(r"\s", "", label_key(label)).lower()


def body(lines: List[str]) -> str:
    return "\n".join(l for l in lines if not PAGE_LINE.match(l.strip()))


def line_pages(g: Dict[str, Any]) -> List[int]:
    page, out = g["start_page"], []
    for l in g["lines"]:
        m = PAGE_LINE.match(l.strip())
        if m:
            page = int(m.group(1))
        out.append(page)
    return out


def section_of(topic_key: Optional[str]) -> Optional[str]:
    if topic_key in (None, "END"):
        return None
    if topic_key.upper().startswith("NEW:"):
        m = re.match(r"(\d{1,2}\.\d{1,2})", topic_key[4:].strip())
        return m.group(1) if m else None
    return topic_key


def words(s: str) -> set:
    return {w for w in re.findall(r"[a-z]{3,}", (s or "").lower()) if w not in {"the", "and", "of", "for", "with"}}


def name_labels(s: str) -> Tuple[Optional[str], Optional[str]]:
    """The book number (3.6.2) and letter label ('p' of 'p-Block', 'b' of '(b) Ionic Radius') a NEW name carries."""
    num = re.match(r"\s*(\d{1,2}(?:\.\d{1,2})+)", s or "")
    letter = re.search(r"(?i)(?:^|[\s(])([a-z])(?:-\s|-[a-z]|\))", s or "")
    return (num.group(1) if num else None), (letter.group(1).lower() if letter else None)


def same_proposal(a: str, b: str) -> bool:
    """Two NEW names in one section are the same idea: enough shared words and no different book number or letter
    label ('3.6.1 The s-Block Elements' and '3.6.2 The p-Block Elements' share every long word but are not)."""
    (na, la), (nb, lb) = name_labels(a), name_labels(b)
    if (na and nb and na != nb) or (la and lb and la != lb):
        return False
    return len(words(a) & words(b)) / max(1, min(len(words(a)), len(words(b)))) >= SIMILAR


def clean_name(s: str, number: Optional[str] = None) -> str:
    """A reviewer's Title Case name in the app's style: no book number (unless `number` is given), small words lower
    case, block letters as the book prints them: '3.6 Types Of Elements: S-, P- Blocks' -> 'Types of Elements: s-, p- Blocks'."""
    s = re.sub(r"^\s*\d{1,2}(?:\.\d{1,2})+\.?\s*", "", s or "").strip()
    s = title_case(s) if not any(c.islower() for c in s) else " ".join(
        w if not i or w.lower() not in SMALL_WORDS else w.lower() for i, w in enumerate(s.split()))
    s = re.sub(r"\b([SPDF])-(?=\s|,|[A-Z])", lambda m: m.group(1).lower() + "-", s)
    return f"{number} {s}" if number else s


def norm_words(s: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", re.sub(r"\$[^$]*\$", " ", s or "").lower())


def word_spans(line: str) -> List[Tuple[str, int]]:
    if PAGE_LINE.match(line.strip()):
        return []
    maths = [(m.start(), m.end()) for m in re.finditer(r"\$[^$]*\$", line)]
    return [(m.group(0).lower(), m.start()) for m in re.finditer(r"[A-Za-z0-9]+", line)
            if not any(a <= m.start() < b for a, b in maths)]


# ======================================================================================================== taxonomy
def taxonomy(sb, chapter_id: str) -> List[Tuple[str, Dict[str, Any], List[Tuple[str, Dict[str, Any]]]]]:
    """[(section number, topic row, [(subtopic key, subtopic row)])]; unnumbered (custom/video) topics are skipped."""
    rows = sb.table("topics").select("id,name,section_number,subtopics(id,name,anchor_text,section_number)") \
        .eq("chapter_id", chapter_id).execute().data or []
    out = []
    for t in rows:
        sec = (t.get("section_number") or "").strip()
        if not sec:
            m = re.match(r"(\d{1,2}\.\d{1,2})\s", t["name"] or "")
            sec = m.group(1) if m else None
        if not sec:
            continue
        subs = sorted(t.get("subtopics") or [], key=lambda s: (sub_number(s) or [999], s["name"]))
        out.append((sec, t, [(f"{sec}-S{i}", s) for i, s in enumerate(subs, 1)]))
    out.sort(key=lambda x: [int(v) for v in x[0].split(".")])
    return out


def sub_number(s: Dict[str, Any]) -> Optional[List[int]]:
    """The book sub-heading a subtopic is: its section_number (set by align_markers) or a number in its name."""
    num = (s.get("section_number") or "").strip()
    if not num:
        m = re.match(r"^\d+(?:\.\d+)+", s.get("name") or "")
        num = m.group(0) if m else ""
    return [int(x) for x in num.split(".")] if num else None


def taxonomy_text(tax) -> str:
    lines = []
    for sec, t, subs in tax:
        lines.append(f"{sec}  {re.sub(r'^\d{1,2}\.\d{1,2}\s+', '', t['name'])}")
        lines += [f"    {k}  {s['name']}" + (f"  (book {s['section_number']})" if s.get("section_number") else "")
                  for k, s in subs]
    return "\n".join(lines) or "(no topics yet: mark every section and subtopic as NEW)"


# ======================================================================================================== 1. pages
def _sub_pdf(doc, n: int) -> bytes:
    import pypdfium2 as pdfium
    dst = pdfium.PdfDocument.new()
    dst.import_pages(doc, [n - 1])
    buf = io.BytesIO()
    dst.save(buf)
    return buf.getvalue()


def _parse_page(raw: str) -> Tuple[str, Optional[list]]:
    text, _, figs = (raw or "").partition("<<<FIGURES>>>")
    try:
        m = re.search(r"\[.*\]", figs, flags=re.S)
        figures = json.loads(m.group(0)) if m else []
    except Exception:
        figures = None
    return text.strip(), figures


def page_problems(text: str, figures, ref_len: int, keys: set) -> List[str]:
    problems = []
    if REFUSAL.search(text[-400:] if len(text) > 400 else text):
        problems.append("refused")
    clean = strip_marks(text).replace("**", "")
    if ref_len > 400 and page_len(clean) < MIN_RATIO * ref_len:
        problems.append(f"short ({page_len(clean)}/{ref_len} chars)")
    if figures is None:
        problems.append("figure list is not valid JSON")
    for line in text.splitlines():
        m = MARKER.match(line.strip())
        if m and not m.group(2).upper().startswith("NEW:") and m.group(2).strip() not in keys:
            problems.append(f"unknown marker key {m.group(2).strip()}")
    return problems


def transcribe_page(model: str, chapter: str, n: int, pdf_b64: str, png_b64: str, ref_text: str, tax_text: str,
                    keys: set, cache_dir: str) -> Dict[str, Any]:
    path = os.path.join(cache_dir, f"p{n:02d}.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from backend.services.llm_providers import get_chat_client
    client, log, best = get_chat_client("openai"), [], None
    ref_len = page_len(ref_text)
    t0 = time.perf_counter()
    for attempt in range(TRIES):
        try:
            resp = client.chat.completions.create(
                model=model, reasoning_effort="low", max_completion_tokens=16000,
                messages=[{"role": "user", "content": [
                    {"type": "file", "file": {"filename": f"p{n}.pdf", "file_data": "data:application/pdf;base64," + pdf_b64}},
                    {"type": "image_url", "image_url": {"url": "data:image/png;base64," + png_b64, "detail": "high"}},
                    {"type": "text", "text": PAGE_PROMPT.format(n=n, chapter=chapter, taxonomy=tax_text)}]}])
        except Exception as e:
            log.append({"attempt": attempt + 1, "problems": [f"API error: {type(e).__name__}: {str(e)[:120]}"], "prompt": 0, "completion": 0})
            continue
        text, figures = _parse_page(resp.choices[0].message.content)
        problems = page_problems(text, figures, ref_len, keys)
        log.append({"attempt": attempt + 1, "problems": problems, "prompt": resp.usage.prompt_tokens,
                    "completion": resp.usage.completion_tokens})
        if best is None or (not problems and best["problems"]) or \
                (bool(problems) == bool(best["problems"]) and page_len(text) > page_len(best["text"])):
            best = {"text": text, "figures": figures or [], "problems": problems}
        if not problems:
            break
    fallback = False
    if best is None or best["problems"]:
        # still cut off / refused: the PDF text layer keeps the page complete (formulas may be garbled); flagged
        best = {"text": f"<<<PAGE {n}>>>\n{ref_text}", "figures": (best or {}).get("figures") or [],
                "problems": (best or {}).get("problems") or ["no answer"]}
        fallback = True
    rec = {"page": n, **best, "fallback": fallback, "ref_len": ref_len, "log": log, "model": model,
           "seconds": round(time.perf_counter() - t0, 1)}
    if not fallback or not any(p.startswith("API error") for p in best["problems"]):
        json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)   # API outages are retried next run
    return rec


# ======================================================================================================== 1b. align
ALIGN_PROMPT = """You link the NCERT chapter "{chapter}" to a study app's existing syllabus tree. The book was copied page
by page and a marker was written where a topic or subtopic starts, but the markers below say NEW: the copier could not
match them to the app's list (often because the app's topics carry no section numbers).

BOOK HEADINGS (in order, page in brackets):
{headings}

APP TOPICS AND SUBTOPICS (two topics can be copies of the same section):
{tree}

NEW MARKERS (in reading order; "then" = the text that follows the marker):
{markers}

Decide, using the meaning of the names and the text, not just spelling:
1. "topics": for every app topic, the book section number (like "1.3") it is, or null if the book has no such section.
   Copies of the same section get the same number.
2. "subtopics": for every app subtopic, the numbered book sub-heading (like "1.3.4") it is, or null if it has none.
3. "markers": for every marker, what starts there:
   - an app topic ref (T3) where that book section starts;
   - an app subtopic ref (S7) where that subtopic's text starts (a numbered sub-heading like 1.3.4 is a subtopic,
     never a topic), and also where the book RETURNS to a subtopic after a box or another subtopic (e.g. list items
     "1. Mass per cent, 2. Molarity" that the subtopic's opening paragraph announced belong to that subtopic);
   - "NONE" if nothing new starts (an example, a box, a subtopic that just continues);
   - "INTRO" for the chapter's opening text before its first numbered section;
   - "NEW" only if the book starts a section or a distinct subtopic that no app topic/subtopic covers.
Return only JSON: {{"topics": [{{"ref": "T1", "section": "1.1"}}], "subtopics": [{{"ref": "S1", "heading": "1.2.1"}}],
"markers": [{{"id": "M1", "to": "T1"}}]}}"""


def _ref_counts(sb, topic_ids: List[str]) -> Dict[str, int]:
    """How much of the app hangs on each topic (questions on its subtopics + practice sessions): the copy to keep."""
    out = {}
    for tid in topic_ids:
        subs = [s["id"] for s in sb.table("subtopics").select("id").eq("topic_id", tid).execute().data or []]
        q = sb.table("questions").select("id", count="exact", head=True).in_("subtopic_id", subs).execute().count if subs else 0
        p = sb.table("practice_sessions").select("id", count="exact", head=True).eq("topic_id", tid).execute().count
        out[tid] = int(q or 0) + int(p or 0)
    return out


def align_markers(sb, model: str, chapter_id: str, chapter: str, recs: List[Dict[str, Any]], tax,
                  cache_path: str) -> Tuple[list, Dict[str, Any]]:
    """NEW markers -> existing topics/subtopics, decided by Terra (text only, one call) and checked by code.

    Chapters whose topics have no section numbers (e.g. hand-made chemistry lists) get every marker as NEW; without
    this step each heading became a new topic. Terra matches the app's topics to the book's sections, subtopics to the
    numbered sub-headings, and every NEW marker to a topic/subtopic (or NONE / INTRO / NEW). Code checks every answer
    (the section is printed in the book, a subtopic belongs to its topic), saves the numbers on the topics/subtopics
    that had none (of copied topics, only the one with the most questions/practice), and rewrites the markers in recs.
    Only markers still NEW go on to the Muse review. Returns (taxonomy, report)."""
    marks = []   # (rec index, line index, kind, label)
    for ri, r in enumerate(recs):
        for li, line in enumerate(r["text"].splitlines()):
            m = MARKER.match(line.strip())
            if m and m.group(2).strip().upper().startswith("NEW:"):
                marks.append((ri, li, m.group(1), m.group(2).strip()[4:].strip()))
    if not marks:
        return tax, {}
    rows = sb.table("topics").select("id,name,section_number,source,subtopics(id,name,section_number)") \
        .eq("chapter_id", chapter_id).execute().data or []
    headings = []
    for r in recs:
        for line in r["text"].splitlines():
            m = BOOK_HEAD.match(line.strip())
            if m and not END_HEAD.match(line.strip()):
                headings.append((m.group(1), re.sub(r"\*", "", m.group(2)).strip(), r["page"]))
    book_secs = {h for h, _, _ in headings if h.count(".") == 1}
    book_subs = {h for h, _, _ in headings if h.count(".") == 2}
    tref = {f"T{i}": t for i, t in enumerate(rows, 1)}
    sref, n = {}, 0
    tree = []
    for ref, t in tref.items():
        tree.append(f"{ref}  {t['name']}" + (f"  [section {t['section_number']}]" if t.get("section_number") else ""))
        for s in t.get("subtopics") or []:
            n += 1
            sref[f"S{n}"] = (s, t)
            tree.append(f"    S{n}  {s['name']}" + (f"  [{s['section_number']}]" if s.get("section_number") else ""))
    mlines = []
    for k, (ri, li, kind, label) in enumerate(marks, 1):
        lines = recs[ri]["text"].splitlines()[li + 1:]
        after = " ".join(" ".join(l for l in lines if not MARKER.match(l.strip())).split())[:180]
        mlines.append(f"M{k} (page {recs[ri]['page']}, {'topic' if kind == 'T' else 'subtopic'}) \"{label}\" then: \"{after}\"")
    prompt = ALIGN_PROMPT.format(chapter=chapter, tree="\n".join(tree) or "(none)", markers="\n".join(mlines),
                                 headings="\n".join(f"{h}  {name}  [{p}]" for h, name, p in headings) or "(none found)")
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    if cache.get("prompt") == prompt:
        ans, usage = cache["body"], cache.get("usage")
    else:
        from backend.services.llm_providers import get_chat_client
        resp = get_chat_client("openai").chat.completions.create(
            model=model, reasoning_effort="medium", max_completion_tokens=12000, messages=[{"role": "user", "content": prompt}])
        ans = _json(resp.choices[0].message.content)
        usage = {"prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens}
        json.dump({"prompt": prompt, "body": ans, "usage": usage}, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    report = {"usage": usage, "problems": [], "numbered_topics": [], "numbered_subtopics": [], "duplicate_topics": []}

    # topics: the section each one is (a number printed in the book), one kept copy per section
    by_sec: Dict[str, List[Dict[str, Any]]] = {}
    for a in ans.get("topics") or []:
        t, sec = tref.get(str(a.get("ref"))), str(a.get("section") or "").strip()
        if not t or not sec:
            continue
        if sec not in book_secs:
            report["problems"].append(f"{a.get('ref')} '{t['name']}': section {sec} is not a book heading")
            continue
        if t.get("section_number") and t["section_number"].strip() != sec:
            report["problems"].append(f"'{t['name']}' already has section {t['section_number']}, Terra said {sec}: kept")
            continue
        by_sec.setdefault(sec, []).append(t)
    for t in rows:   # topics already numbered stay the kept copy of their section
        if t.get("section_number") and t["section_number"].strip() in by_sec and t not in by_sec[t["section_number"].strip()]:
            by_sec[t["section_number"].strip()].insert(0, t)
    keep: Dict[str, Dict[str, Any]] = {}   # section -> kept topic
    canon: Dict[str, Dict[str, Any]] = {}  # any copy's id -> kept topic
    for sec, ts in by_sec.items():
        numbered = [t for t in ts if (t.get("section_number") or "").strip() == sec]
        if numbered:
            kept = numbered[0]
        else:
            counts = _ref_counts(sb, [t["id"] for t in ts]) if len(ts) > 1 else {}
            kept = max(ts, key=lambda t: (counts.get(t["id"], 0), t.get("source") != "textbook"))
            sb.table("topics").update({"section_number": sec}).eq("id", kept["id"]).execute()
            kept["section_number"] = sec
            report["numbered_topics"].append(f"{sec} {kept['name']}")
        keep[sec] = kept
        for t in ts:
            canon[t["id"]] = kept
            if t is not kept:
                report["duplicate_topics"].append({"section": sec, "kept": kept["id"], "duplicate": t["id"], "name": t["name"]})
    for t in rows:
        if (t.get("section_number") or "").strip() and t["id"] not in canon:
            canon[t["id"]] = t
    for a in ans.get("subtopics") or []:
        s, t = sref.get(str(a.get("ref")), (None, None))
        head = str(a.get("heading") or "").strip()
        if not s or not head or s.get("section_number") or keep.get((t.get("section_number") or "").strip()) is not t:
            continue
        if head not in book_subs or not head.startswith(t["section_number"] + "."):
            report["problems"].append(f"{a.get('ref')} '{s['name']}': heading {head} is not a book sub-heading of its topic")
            continue
        sb.table("subtopics").update({"section_number": head}).eq("id", s["id"]).execute()
        s["section_number"] = head
        report["numbered_subtopics"].append(f"{head} {s['name']}")

    old_key_id = {k: s["id"] for _, _, subs in tax for k, s in subs}
    tax = taxonomy(sb, chapter_id)   # keys now follow the book's numbering
    key_of = {s["id"]: k for _, _, subs in tax for k, s in subs}
    sec_of_topic = {t["id"]: sec for sec, t, _ in tax}

    def sub_key(s, t) -> Optional[str]:
        if s["id"] in key_of:
            return key_of[s["id"]]
        kept = canon.get(t["id"])   # a subtopic of a duplicate copy -> the same-named subtopic of the kept copy
        if kept:
            same = next((k for sec, tt, subs in tax if tt["id"] == kept["id"] for k, ss in subs
                         if re.sub(r"\W", "", ss["name"].lower()) == re.sub(r"\W", "", s["name"].lower())), None)
            return same
        return None

    decided = {str(m.get("id")): str(m.get("to") or "").strip() for m in ans.get("markers") or []}
    edits: Dict[int, Dict[int, Optional[str]]] = {}
    current, counts = None, {"topic": 0, "subtopic": 0, "none": 0, "intro": 0, "new": 0}
    for k, (ri, li, kind, label) in enumerate(marks, 1):
        to = decided.get(f"M{k}", "NEW")
        new_line: Optional[str] = f"@@{kind} NEW: {label}@@"
        if to.upper() in ("NONE", "INTRO"):
            new_line = None
            counts[to.lower()] += 1
        elif to in tref:
            kept = canon.get(tref[to]["id"])
            sec = sec_of_topic.get(kept["id"]) if kept else None
            if sec:
                new_line, current = f"@@T {sec}@@", sec
                counts["topic"] += 1
            else:
                report["problems"].append(f"M{k} '{label}': {to} has no book section")
        elif to in sref:
            key = sub_key(*sref[to])
            if key:
                sec = key.rsplit("-S", 1)[0]
                new_line = (f"@@T {sec}@@\n" if sec != current else "") + f"@@S {key}@@"
                current = sec
                counts["subtopic"] += 1
            else:
                report["problems"].append(f"M{k} '{label}': {to} is a subtopic of a topic with no book section")
        if new_line and "NEW:" in new_line:
            counts["new"] += 1
            if kind == "T" and not SUBHEAD_NEW.match("NEW: " + label):
                m = re.match(r"(\d{1,2}\.\d{1,2})\b", label)
                current = m.group(1) if m else current
        edits.setdefault(ri, {})[li] = new_line
    for ri, r in enumerate(recs):   # rewrite: NEW markers as decided, keyed markers re-keyed to the new numbering
        lines = r["text"].splitlines()
        for li, line in enumerate(lines):
            m = MARKER.match(line.strip())
            if li in edits.get(ri, {}):
                lines[li] = edits[ri][li]
            elif m and m.group(1) == "S" and m.group(2).strip() in old_key_id:
                lines[li] = f"@@S {key_of.get(old_key_id[m.group(2).strip()], m.group(2).strip())}@@"
        r["text"] = "\n".join(l for l in lines if l is not None)
    report["markers"] = counts
    return tax, report


# ======================================================================================================== 2. walk
def walk(recs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    segs, topic, sub, ended, page = [], None, None, False, 1

    def open_seg():
        segs.append({"topic": topic, "sub": sub, "pages": [], "lines": [], "start_page": page})

    open_seg()
    for r in sorted(recs, key=lambda r: r["page"]):
        page = r["page"]
        segs[-1]["lines"].append(f"<<<PAGE {page}>>>")
        for line in r["text"].splitlines():
            s = line.strip()
            if s.startswith("<<<PAGE"):
                continue
            m = MARKER.match(s)
            if m and not ended:
                if m.group(1) == "T" and not SUBHEAD_NEW.match(m.group(2).strip()):   # "NEW: 1.3.4 ..." is a subtopic
                    topic, sub = m.group(2).strip(), None
                else:
                    sub = m.group(2).strip()
                open_seg()
                continue
            if m:
                continue
            if END_HEAD.match(s) and not ended:
                topic, sub, ended = "END", None, True
                open_seg()
            seg = segs[-1]
            seg["lines"].append(line)
            if page not in seg["pages"] and s:
                seg["pages"].append(page)
    segs = [g for g in segs if body(g["lines"]).strip()]
    merged = []   # a heading / intro before the first subtopic joins the subtopic that follows it
    for g in reversed(segs):
        nxt = merged[-1] if merged else None
        if g["sub"] is None and g["topic"] != "END" and nxt and nxt["topic"] != "END" and \
                (g["topic"] is None or g["topic"] == nxt["topic"]):
            nxt["lines"] = g["lines"] + nxt["lines"]
            nxt["pages"] = sorted(set(g["pages"]) | set(nxt["pages"]))
            nxt["start_page"] = g["start_page"]
            continue
        merged.append(g)
    return list(reversed(merged))


# ======================================================================================================== 3. gap fill
def fill_missing(model: str, chapter: str, segs, tax, cache_path: str) -> Tuple[list, Dict[str, Any]]:
    from backend.services.llm_providers import get_chat_client
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    report = {}
    for sec, t, subs in tax:
        idx = [i for i, g in enumerate(segs) if section_of(g["topic"]) == sec]
        if not idx:
            continue
        have = {segs[i]["sub"] for i in idx}
        missing = [(k, s) for k, s in subs if k not in have]
        if not missing:
            continue
        text = "\n\n".join(f"[passage: {segs[i]['sub']}]\n" + body(segs[i]["lines"]).strip() for i in idx)
        prompt = FILL_PROMPT.format(section=sec, chapter=chapter, text=text,
                                    missing="\n".join(f"  {k}  {s['name']}" for k, s in missing),
                                    all_subs="\n".join(f"  {k}  {s['name']}" for k, s in subs))
        if cache.get(sec, {}).get("prompt") == prompt:
            ans = cache[sec]["body"]
        else:
            resp = get_chat_client("openai").chat.completions.create(
                model=model, reasoning_effort="low", max_completion_tokens=4000, messages=[{"role": "user", "content": prompt}])
            ans = _json(resp.choices[0].message.content)
            cache[sec] = {"prompt": prompt, "body": ans, "tokens": resp.usage.prompt_tokens + resp.usage.completion_tokens}
            json.dump(cache, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        found = {}
        for st in ans.get("starts") or []:
            key, fw = st.get("key"), st.get("first_words")
            if key not in dict(missing) and len(missing) == 1:
                key = missing[0][0]
            if key not in dict(missing):
                continue
            if not fw:
                found[key] = "book does not teach it (Terra)"
                continue
            want, hit = norm_words(fw)[:6], None
            for i in idx:
                stream = [(w, li, m) for li, line in enumerate(segs[i]["lines"]) for w, m in word_spans(line)]
                only = [w for w, _, _ in stream]
                at = next((j for j in range(len(only)) if only[j:j + len(want)] == want), None)
                if at is not None:
                    hit = (i, stream[at][1], stream[at][2])
                    break
            if not hit:
                found[key] = f"start words not found in the text: '{fw[:60]}'"
                continue
            i, li, cut = hit
            g = segs[i]
            if cut > 0:
                line = g["lines"][li]
                g["lines"][li:li + 1] = [line[:cut].rstrip(), line[cut:]]
                li += 1
            if li == 0 or not any(l.strip() and not l.lstrip().startswith("#") for l in g["lines"][:li]
                                  if not PAGE_LINE.match(l.strip())):   # nothing but the section heading before it
                g["sub"] = key
            else:
                pg = line_pages(g)
                new = {"topic": g["topic"], "sub": key, "pages": sorted(set(pg[li:])), "lines": g["lines"][li:], "start_page": pg[li]}
                g["lines"], g["pages"] = g["lines"][:li], sorted(set(pg[:li]))
                segs.insert(i + 1, new)
                idx = sorted([j + (1 if j > i else 0) for j in idx] + [i + 1])
            found[key] = "split at: " + fw[:60]
        report[sec] = {"missing": [k for k, _ in missing], "result": found, "tokens": cache.get(sec, {}).get("tokens")}
    return segs, report


# ======================================================================================================== 4. proposals
def collect_proposals(segs) -> List[Dict[str, Any]]:
    props = []
    for i, g in enumerate(segs):
        # a NEW topic is proposed even when its heading text merged into its first subtopic (walk); the segment
        # itself belongs to the topic proposal only when it has no subtopic
        for kind, key in (("topic", g["topic"]), ("subtopic", g["sub"])):
            if not key or not key.upper().startswith("NEW:"):
                continue
            name, sec, text = key[4:].strip(), section_of(g["topic"]), body(g["lines"]).strip()
            same = next((p for p in props if p["kind"] == kind and p["section"] == sec and same_proposal(p["name"], name)), None)
            if kind == "topic" and g["sub"] is not None:
                if not same:
                    props.append({"id": f"P{len(props) + 1}", "kind": kind, "section": sec, "name": name, "names": [name],
                                  "anchor": " ".join(re.sub(r"[#*$\\]", "", text).split()[:12]), "excerpt": text[:400],
                                  "chars": len(text), "pages": list(g["pages"]), "segments": []})
                continue
            if same:
                same["segments"].append(i)
                same["chars"] += len(text)
                same["pages"] = sorted(set(same["pages"]) | set(g["pages"]))
                same["names"].append(name)
                continue
            props.append({"id": f"P{len(props) + 1}", "kind": kind, "section": sec, "name": name, "names": [name],
                          "anchor": " ".join(re.sub(r"[#*$\\]", "", text).split()[:12]), "excerpt": text[:400],
                          "chars": len(text), "pages": list(g["pages"]), "segments": [i]})
    return props


def review_proposals(reviewer: str, chapter: str, tax, props, cache_path: str) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any]]:
    if not props:
        return {}, {}
    from backend.services.llm_providers import get_chat_client, provider_for_model
    by_sec: Dict[Optional[str], list] = {}
    for p in props:
        by_sec.setdefault(p["section"], []).append(p)
    blocks = []
    for sec, ps in by_sec.items():
        t = next((x for x in tax if x[0] == sec), None)
        existing = "\n".join(f"    {k}  {s['name']}" for k, s in t[2]) if t else "    (section not in the list)"
        blocks.append(f"SECTION {sec}: {t[1]['name'] if t else 'NEW'}\n  existing subtopics:\n{existing}\n  proposals:\n" +
                      "\n".join(f"    {p['id']} ({p['kind']}) \"{p['name']}\" - {p['chars']} chars, pages {p['pages']}; starts: "
                                f"\"{p['excerpt'][:300]}\"" for p in ps))
    prompt = REVIEW_PROMPT.format(chapter=chapter, sections="\n\n".join(blocks))
    cached = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    if cached.get("prompt") == prompt:
        ans, usage = cached["body"], {**cached["usage"], "cached": True}
    else:
        provider = provider_for_model(reviewer)
        extra = {"reasoning_effort": "medium", "temperature": 0} if provider == "meta" else {"reasoning_effort": "medium"}
        resp = get_chat_client(provider).chat.completions.create(model=reviewer, messages=[{"role": "user", "content": prompt}], **extra)
        ans = _json(resp.choices[0].message.content)
        usage = {"prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens}
        json.dump({"prompt": prompt, "body": ans, "usage": usage}, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    decisions = {d.get("id"): d for d in ans.get("decisions") or [] if isinstance(d, dict)}
    keys_by_sec = {sec: {k: s for k, s in subs} for sec, _, subs in tax}
    names_by_sec = {sec: {re.sub(r"\W", "", s["name"].lower()) for _, s in subs} for sec, _, subs in tax}
    pid = {p["id"]: p for p in props}
    out = {}
    for p in props:   # code validates every decision before anything is written
        d = dict(decisions.get(p["id"]) or {"decision": None})
        dec, into, problem = d.get("decision"), d.get("into"), None
        if dec == "create":
            d["final_name"] = (d.get("final_name") or p["name"]).strip()
            if p["kind"] == "subtopic" and re.sub(r"\W", "", d["final_name"].lower()) in names_by_sec.get(p["section"], set()):
                problem = "final name repeats an existing subtopic"
            if p["kind"] == "subtopic" and p["section"] not in keys_by_sec and not any(
                    q["kind"] == "topic" and q["section"] == p["section"] and (decisions.get(q["id"]) or {}).get("decision") == "create" for q in props):
                problem = "its section has no topic"
        elif dec in ("merge_existing", "reject"):
            if p["kind"] == "topic":
                if into not in keys_by_sec:
                    problem = f"'{into}' is not an existing topic"
            elif into not in keys_by_sec.get(p["section"], {}):
                problem = f"'{into}' is not an existing subtopic of section {p['section']}"
        elif dec == "merge_proposal":
            tgt = pid.get(into)
            if not tgt or tgt["section"] != p["section"] or (decisions.get(into) or {}).get("decision") != "create":
                problem = f"'{into}' is not a created proposal of the same section"
        else:
            problem = "no decision"
        d.update(status="invalid" if problem else "valid", problem=problem)
        out[p["id"]] = d
    return out, usage


def numbered_topic_names(sb, chapter_id: str) -> bool:
    """Whether the subject names its topics with the book number ('4.1 Introduction', as Physics does) or without
    (Chemistry): most topics of the subject's other chapters decide; none yet -> without."""
    ch = sb.table("chapters").select("subject_id").eq("id", chapter_id).execute().data or []
    if not ch:
        return False
    others = [c["id"] for c in sb.table("chapters").select("id").eq("subject_id", ch[0]["subject_id"]).execute().data or []
              if c["id"] != chapter_id]
    names = [t["name"] or "" for t in (sb.table("topics").select("name").in_("chapter_id", others).execute().data or [])] if others else []
    return sum(bool(re.match(r"\d{1,2}\.\d{1,2}\s", n)) for n in names) * 2 > len(names) > 0


def apply_decisions(sb, chapter_id: str, run_id: str, reviewer: str, tax, props, decisions, numbered_names: bool = False):
    """Creates approved topics/subtopics (names cleaned; topic names carry the book number when the subject's do;
    a subtopic named after a numbered book sub-heading gets that number). Returns ({proposal id: (topic_id,
    subtopic_id)}, proposal rows in order)."""
    topic_by_sec = {sec: t for sec, t, _ in tax}
    sub_by_key = {k: s for _, _, subs in tax for k, s in subs}
    target, rows = {}, []
    ordered = sorted(props, key=lambda p: p["kind"] != "topic")
    for p in ordered:
        d = decisions.get(p["id"]) or {}
        created = merged = None
        if d.get("status") == "valid":
            if d["decision"] == "create" and p["kind"] == "topic":
                d["final_name"] = clean_name(d["final_name"], p["section"] if numbered_names else None)
                created = sb.table("topics").insert({"chapter_id": chapter_id, "name": d["final_name"], "source": "textbook",
                                                     "section_number": p["section"]}).execute().data[0]["id"]
                topic_by_sec[p["section"]] = {"id": created, "name": d["final_name"]}
                target[p["id"]] = (created, None)
            elif d["decision"] == "create":
                d["final_name"] = clean_name(d["final_name"])
                num = next((n for n, _ in map(name_labels, p["names"]) if n and n.count(".") == 2
                            and p["section"] and n.startswith(p["section"] + ".")), None)
                topic = topic_by_sec.get(p["section"])
                if topic:
                    created = sb.table("subtopics").insert({"topic_id": topic["id"], "name": d["final_name"], "source": "textbook",
                                                            "anchor_text": p["anchor"], "section_number": num}).execute().data[0]["id"]
                target[p["id"]] = ((topic or {}).get("id"), created)
            elif d["decision"] in ("merge_existing", "reject"):
                if p["kind"] == "topic":
                    target[p["id"]] = (topic_by_sec.get(d["into"], {}).get("id"), None)
                elif d["decision"] == "reject" and p["excerpt"].lstrip().startswith("#"):
                    # a rejected sub-heading ('3.7.1 Trends in Physical Properties') introduces what follows it:
                    # attach_orphans gives it the next subtopic of its topic, whatever the reviewer named
                    target[p["id"]] = (topic_by_sec[p["section"]]["id"], None)
                else:
                    merged = sub_by_key[d["into"]]["id"]
                    target[p["id"]] = (topic_by_sec[p["section"]]["id"], merged)
        rows.append({"chapter_id": chapter_id, "run_id": run_id, "kind": p["kind"], "section_number": p["section"],
                     "proposed_name": " / ".join(dict.fromkeys(p["names"])), "anchor_text": p["anchor"], "pages": p["pages"],
                     "chars": p["chars"], "decision": d.get("decision"), "final_name": d.get("final_name"),
                     "merged_into": merged, "created_id": created, "reviewer": reviewer,
                     "reason": d.get("problem") or d.get("reason"), "status": "applied" if d.get("status") == "valid" else "invalid"})
    for p in props:
        d = decisions.get(p["id"]) or {}
        if d.get("status") == "valid" and d["decision"] == "merge_proposal":
            target[p["id"]] = target.get(d["into"], (None, None))
    return target, list(zip([p["id"] for p in ordered], rows))


# ======================================================================================================== 5. chunks
def split_long(g) -> List[Tuple[str, List[int]]]:
    paras, para, para_pages = [], [], set()
    for line, pg in zip(g["lines"], line_pages(g)):
        if PAGE_LINE.match(line.strip()):
            continue
        if not line.strip():
            if para:
                paras.append(("\n".join(para), para_pages))
            para, para_pages = [], set()
            continue
        para.append(line)
        para_pages.add(pg)
    if para:
        paras.append(("\n".join(para), para_pages))
    pieces, cur, cur_pages = [], [], set()
    for text, pgs in paras:
        if cur and sum(len(t) for t in cur) + len(text) > MAX_CHUNK:
            pieces.append(("\n\n".join(cur), sorted(cur_pages)))
            cur, cur_pages = [], set()
        cur.append(text)
        cur_pages |= pgs
    if cur:
        pieces.append(("\n\n".join(cur), sorted(cur_pages)))
    return pieces


def build_chunks(segs, tax, props, target, key_ids: Optional[Dict[str, str]] = None) -> List[Dict[str, Any]]:
    """key_ids: subtopic key -> id of the taxonomy the segments were keyed with. Keys are positions in a section's
    sorted subtopics, so after subtopics are created '3.6-S2' can name another subtopic in a re-read `tax`."""
    topic_by_sec = {sec: t for sec, t, _ in tax}
    sub_by_key = {k: {"id": i} for k, i in key_ids.items()} if key_ids is not None else \
        {k: s for _, _, subs in tax for k, s in subs}
    seg_prop = {i: p for p in props for i in p["segments"]}
    chunks = []
    for i, g in enumerate(segs):
        sec = section_of(g["topic"])
        topic_id = (topic_by_sec.get(sec) or {}).get("id")
        sub_id, prop = None, seg_prop.get(i)
        if prop:
            t_id, s_id = target.get(prop["id"], (None, None))
            topic_id, sub_id = t_id or topic_id, s_id
        elif g["sub"] in sub_by_key:
            sub_id = sub_by_key[g["sub"]]["id"]
        for piece, pages in split_long(g):
            chunks.append({"section_number": sec, "topic_id": topic_id, "subtopic_id": sub_id, "subtopic_key": g["sub"],
                           "proposal": prop["id"] if prop else None, "page_start": min(pages), "page_end": max(pages),
                           "chunk_text": piece,
                           "formulas": [{"latex": m.group(1).strip(), "number": m.group(2)} for m in DISPLAY.finditer(piece)]
                                       + [{"latex": m.group(1).strip(), "number": None} for m in INLINE.finditer(piece)] or None,
                           "key_terms": sorted({b.strip() for b in BOLD.findall(piece) if not NOT_TERM.match(b.strip())}) or None,
                           "figures": sorted({label_key(f"Fig. {a}{(' ' + b) if b else ''}") for a, b in FIGREF.findall(piece)}) or None})
    return chunks


def attach_orphans(sb, chapter_id: str, chunks: List[Dict[str, Any]], tax) -> Dict[str, Any]:
    """Every chunk of a topic gets a subtopic. A topic with no subtopics (a book section without sub-headings) gets one
    subtopic named like the topic; a lead-in chunk of a topic that has subtopics (the section's opening paragraph,
    the '3.7.1 Trends in Physical Properties' heading before its (a)...(e)) joins the next subtopic of its topic, or
    the previous one at the end. Chunks outside any topic (summary, exercises) stay as they are."""
    subs_of = {t["id"]: [s for _, s in subs] for _, t, subs in tax}
    topic_name = {t["id"]: t["name"] for _, t, _ in tax}
    report = {"created": [], "attached": 0}
    for tid in dict.fromkeys(c["topic_id"] for c in chunks if c["topic_id"] and not c["subtopic_id"]):
        if subs_of.get(tid):
            continue
        first = next(c["chunk_text"] for c in chunks if c["topic_id"] == tid)
        anchor = " ".join(re.sub(r"[#*$\\]", "", "\n".join(l for l in first.splitlines() if not l.lstrip().startswith("#"))).split()[:12])
        name = clean_name(topic_name.get(tid, ""))
        row = sb.table("subtopics").insert({"topic_id": tid, "name": name, "source": "textbook",
                                            "anchor_text": anchor}).execute().data[0]
        subs_of[tid] = [row]
        report["created"].append(name)
    for i, c in enumerate(chunks):
        if not c["topic_id"] or c["subtopic_id"]:
            continue
        same = lambda o: o["topic_id"] == c["topic_id"] and o["subtopic_id"]   # noqa: E731
        nxt = next((o for o in chunks[i + 1:] if same(o)), None) or next((o for o in reversed(chunks[:i]) if same(o)), None)
        sid = nxt["subtopic_id"] if nxt else (subs_of[c["topic_id"]][0]["id"] if len(subs_of.get(c["topic_id"]) or []) == 1 else None)
        if sid:
            c["subtopic_id"] = sid
            report["attached"] += 1
    return report


# ======================================================================================================== 5b. enrich
ENRICH_PROMPT = """Below are chunks of section {section} of the NCERT chapter "{chapter}", copied exactly from the book.
For every chunk write:
- "summary": one line (max 20 words) saying what the chunk teaches;
- "key_terms": the terms a student must learn from it, each copied EXACTLY as written in the chunk (max 8);
- "meanings": for each formula listed under the chunk, one short line saying what it states or gives
  (e.g. "gravitational force between two point masses"), keyed by the formula id.
Do not change or add formulas. Return only JSON:
{{"chunks": [{{"id": "c0", "summary": "...", "key_terms": ["..."], "meanings": {{"f0": "..."}}}}]}}

CHUNKS:
{chunks}"""


def enrich_chunks(model: str, chapter: str, chunks: List[Dict[str, Any]], cache_path: str) -> Dict[str, Any]:
    """Summary, key terms and formula meanings per chunk (what the classic path's Muse review wrote), one call per
    section. Code keeps only key terms that appear in the chunk and meanings of formulas that exist."""
    from backend.services.llm_providers import get_chat_client
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    groups: Dict[str, List[int]] = {}
    for i, c in enumerate(chunks):
        groups.setdefault(c["section_number"] or "end", []).append(i)

    def one(item):
        sec, idx = item
        blocks = []
        for k, i in enumerate(idx):
            forms = "\n".join(f"    f{j}: {f['latex']}" for j, f in enumerate(chunks[i]["formulas"] or []))
            blocks.append(f"[c{k}]\n{chunks[i]['chunk_text']}" + (f"\n  formulas:\n{forms}" if forms else ""))
        prompt = ENRICH_PROMPT.format(section=sec, chapter=chapter, chunks="\n\n".join(blocks))
        if cache.get(sec, {}).get("prompt") == prompt:
            return sec, idx, cache[sec]["body"], cache[sec].get("tokens", 0)
        resp = get_chat_client("openai").chat.completions.create(
            model=model, reasoning_effort="low", max_completion_tokens=8000, messages=[{"role": "user", "content": prompt}])
        return sec, idx, {"prompt": prompt, **_json(resp.choices[0].message.content)}, resp.usage.prompt_tokens + resp.usage.completion_tokens

    tokens, kept = 0, {"summaries": 0, "key_terms": 0, "meanings": 0}
    with ThreadPoolExecutor(PARALLEL) as pool:
        results = list(pool.map(one, groups.items()))
    for sec, idx, ans, tok in results:
        prompt = ans.pop("prompt", None) or cache.get(sec, {}).get("prompt")
        cache[sec] = {"prompt": prompt, "body": ans, "tokens": tok}
        tokens += tok
        by_id = {a.get("id"): a for a in ans.get("chunks") or [] if isinstance(a, dict)}
        for k, i in enumerate(idx):
            a, c = by_id.get(f"c{k}") or {}, chunks[i]
            plain = c["chunk_text"].replace("**", "").lower()
            terms = sorted(set(c["key_terms"] or []) | {t.strip() for t in a.get("key_terms") or []
                                                         if isinstance(t, str) and t.strip() and t.strip().lower() in plain})
            c["key_terms"] = terms or None
            c["summary"] = (a.get("summary") or "").strip()[:300] or None
            meanings = a.get("meanings") or {}
            for j, f in enumerate(c["formulas"] or []):
                m = meanings.get(f"f{j}") if isinstance(meanings, dict) else None
                f["meaning"] = (m or "").strip() or None
            kept["summaries"] += bool(c["summary"])
            kept["key_terms"] += len(terms)
            kept["meanings"] += sum(1 for f in c["formulas"] or [] if f.get("meaning"))
    json.dump(cache, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return {"tokens": tokens, **kept}


# ======================================================================================================== 6. figures
def sections_by_page(recs) -> Dict[Tuple[int, str], Optional[str]]:
    current, ended, at_fig = None, False, {}
    for r in sorted(recs, key=lambda r: r["page"]):
        for line in strip_marks(r["text"]).splitlines():
            h = SECTION_HEAD.match(line)
            if h and not ended:
                current = h.group(1)
            elif END_HEAD.match(line):
                current, ended = None, True
            f = re.match(r"\[Figure\s+(?:Fig(?:ure)?\.?\s*)?([^\]:]+)", line)   # "[Figure 2.6: ..." / "[Figure Fig.2.9: ..."
            if f:
                at_fig[(r["page"], fig_key("Fig. " + f.group(1)))] = current
            elif current and not ended:   # first mention in the text ("as shown in Fig. 2.3"): ("ref", key)
                for a, b in FIGREF.findall(line):
                    at_fig.setdefault(("ref", fig_key(f"Fig. {a}{(' ' + b) if b else ''}")), current)
        r["_section_end"] = current
    return at_fig


def figure_section(at_fig, page: int, label: str, page_end: Optional[str]) -> Optional[str]:
    """Where the text first refers to the figure, else where its caption is printed (on two-column pages Terra may
    write a caption after the next heading), else the section the page ends in (portraits, unnumbered drawings)."""
    key = fig_key(label)
    return at_fig.get(("ref", key)) or at_fig.get((page, key)) or page_end


def widen(img, px, step=0.01, most=0.08, ink=200, share=0.01):
    """Grow each crop side while ink still touches it (a label cut by the edge), up to `most` of the page width."""
    W, H = img.size
    g = img.convert("L")
    px = list(px)
    for side in ("left", "top", "right", "bottom"):
        for _ in range(int(most / step)):
            x0, y0, x1, y1 = px
            line = g.crop((x0, y0, x0 + 1, y1) if side == "left" else (x1 - 1, y0, x1, y1) if side == "right"
                          else (x0, y0, x1, y0 + 1) if side == "top" else (x0, y1 - 1, x1, y1))
            vals = list(line.getdata())
            if sum(v < ink for v in vals) / max(1, len(vals)) <= share:
                break
            d = int(step * W)
            if side == "left" and x0 > 0:
                px[0] = max(0, x0 - d)
            elif side == "right" and x1 < W:
                px[2] = min(W, x1 + d)
            elif side == "top" and y0 > 0:
                px[1] = max(0, y0 - d)
            elif side == "bottom" and y1 < H:
                px[3] = min(H, y1 + d)
            else:
                break
    return px


def crop_figures(recs, images: Dict[int, Any], out_dir: str) -> List[Dict[str, Any]]:
    at_fig = sections_by_page(recs)
    os.makedirs(out_dir, exist_ok=True)
    figures, seen = [], set()
    for r in recs:
        img = images[r["page"]]
        W, H = img.size
        for k, f in enumerate(r["figures"], 1):
            label = label_key(f.get("label"))
            # the section where its caption is printed; a figure with no "Fig." number (portrait, activity box) or
            # no caption line takes the section the page ends in
            section = figure_section(at_fig, r["page"], label, r["_section_end"])
            if not label:
                label = f"Unnumbered figure p{r['page']}" + (f" ({k})" if len(r["figures"]) > 1 else "")
            if label in seen:
                continue   # the same figure listed twice (e.g. on two pages): keep the first
            try:
                x0, y0, x1, y1 = [float(v) for v in f["box"]]
            except Exception:
                continue
            m = int(MARGIN * W)
            px = [max(0, int(x0 / 1000 * W) - m), max(0, int(y0 / 1000 * H) - m), min(W, int(x1 / 1000 * W) + m), min(H, int(y1 / 1000 * H) + m)]
            if px[2] - px[0] < 40 or px[3] - px[1] < 40:
                continue
            px = widen(img, px)
            name = f"p{r['page']:02d}_{re.sub(r'[^A-Za-z0-9]+', '_', label).strip('_')}.png"
            img.crop(px).save(os.path.join(out_dir, name))
            seen.add(label)
            figures.append({"page": r["page"], "label": label, "section_number": section, "box": f.get("box"),
                            "caption": "" if label_key(f.get("caption")) == label else f.get("caption"),
                            "inner_labels": f.get("inner_labels") or [], "file": name, "px": px, "page_px": [W, H]})
    return figures


def store_figures(sb, chapter_id: str, model: str, figures, out_dir: str, topic_ids: Dict[str, str]) -> int:
    if not any(b.name == BUCKET for b in sb.storage.list_buckets()):
        sb.storage.create_bucket(BUCKET, options={"public": True})
    manifest = []
    for f in figures:
        path = f"{chapter_id}/{f['file']}"
        with open(os.path.join(out_dir, f["file"]), "rb") as fh:
            sb.storage.from_(BUCKET).upload(path, fh.read(), {"content-type": "image/png", "upsert": "true"})
        url = sb.storage.from_(BUCKET).get_public_url(path).rstrip("?")
        row = {"chapter_id": chapter_id, "page": f["page"], "section_number": f["section_number"],
               "topic_id": topic_ids.get(f["section_number"]), "label": f["label"], "caption": f["caption"],
               "inner_labels": f["inner_labels"], "box": f["box"], "crop_box": {"px": f["px"], "page_px": f["page_px"]},
               "storage_path": path, "image_url": url, "source_model": model, "check_status": "ok", "check_notes": None}
        sb.table("textbook_figures").upsert(row, on_conflict="chapter_id,label").execute()
        manifest.append({k: row[k] for k in ("label", "caption", "inner_labels", "page", "section_number", "topic_id", "image_url")})
    folder = os.path.join(os.path.dirname(DATA_DIR), "textbook_figures")
    os.makedirs(folder, exist_ok=True)
    json.dump({"chapter_id": chapter_id, "figures": manifest}, open(os.path.join(folder, f"{chapter_id}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return len(manifest)


PLACE_PROMPT = """Each figure below is printed on a page of the NCERT chapter "{chapter}" where more than one section
appears, and the text never names it, so its place is unclear. From its caption and the words inside it, decide which
of its candidate sections it illustrates - by meaning, not by where it is printed: a side box, an apparatus or a
scientist's portrait belongs to the section (see its subtopics) that teaches that experiment or that person's work,
even when the box was printed next to another section's text.

{figures}

Return only JSON: {{"figures": [{{"id": "F1", "section": "2.1"}}]}}"""


def page_sections(recs) -> Dict[int, List[Tuple[Optional[str], str]]]:
    """page -> [(section, its text on that page)], the first being the section carried over from the page before."""
    out, current, ended = {}, None, False
    for r in sorted(recs, key=lambda r: r["page"]):
        parts = [[current, []]]
        for line in strip_marks(r["text"]).splitlines():
            h = SECTION_HEAD.match(line)
            if END_HEAD.match(line):
                current, ended = None, True
                parts.append([None, []])
            elif h and not ended:
                current = h.group(1)
                parts.append([current, []])
            parts[-1][1].append(line)
        out[r["page"]] = [(s, "\n".join(ls)) for s, ls in parts if s and "\n".join(ls).strip()]
    return out


def relink_figures(chapter_id: str, model: Optional[str] = None) -> Dict[str, Any]:
    """Sets each stored figure's section/topic from the latest Terra page copies and rewrites the manifest: the
    section whose text first names the figure, else - when its page holds more than one section - Terra picks one
    from the caption and inner labels (one text-only call; code keeps only a candidate), else the caption's place.
    Runs at the end of run_chapter; also repairs figures stored before the label-key fix (Oct 5)."""
    sb = _sb()
    run = latest_run(chapter_id)
    if not run:
        return {"chapter_id": chapter_id, "updated": 0, "note": "no Terra run"}
    recs = sb.table("textbook_pages").select("page,text").eq("chapter_id", chapter_id).eq("run_id", run).order("page").execute().data or []
    at_fig = sections_by_page(recs)
    end_of = {r["page"]: r["_section_end"] for r in recs}
    by_page = page_sections(recs)
    tax = taxonomy(sb, chapter_id)
    topic_ids = {sec: t["id"] for sec, t, _ in tax}
    titles = {sec: t["name"] + " (subtopics: " + "; ".join(x["name"] for _, x in subs) + ")" for sec, t, subs in tax}
    rows = sb.table("textbook_figures").select("id,label,caption,inner_labels,page,section_number,topic_id,image_url") \
        .eq("chapter_id", chapter_id).order("page").execute().data or []
    picked, unclear = {}, []
    for row in rows:
        cands = list(dict.fromkeys(s for s, _ in by_page.get(row["page"], [])))
        if not at_fig.get(("ref", fig_key(row["label"]))) and len(cands) > 1:
            unclear.append((row, cands))
    usage = None
    if unclear:
        name = (sb.table("chapters").select("name").eq("id", chapter_id).execute().data or [{}])[0].get("name") or ""
        blocks = []
        for k, (row, cands) in enumerate(unclear, 1):
            texts = dict(by_page[row["page"]])
            blocks.append(f"F{k}: {row['label']} - caption: \"{row.get('caption') or ''}\"; words inside: {row.get('inner_labels') or []}\n" +
                          "\n".join(f"  candidate {s} {titles.get(s, '')}: \"{' '.join(texts.get(s, '').split())[:500]}\"" for s in cands))
        prompt = PLACE_PROMPT.format(chapter=name, figures="\n\n".join(blocks))
        cache_path = os.path.join(DATA_DIR, chapter_id, "figure_place.json")
        cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
        if cache.get("prompt") == prompt:
            ans = cache["body"]
        else:
            from backend.services.llm_providers import get_chat_client
            resp = get_chat_client("openai").chat.completions.create(
                model=model or _models()[0], reasoning_effort="low", max_completion_tokens=4000,
                messages=[{"role": "user", "content": prompt}])
            ans, usage = _json(resp.choices[0].message.content), {"prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens}
            os.makedirs(os.path.dirname(cache_path), exist_ok=True)
            json.dump({"prompt": prompt, "body": ans, "usage": usage}, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for a in ans.get("figures") or []:
            m = re.match(r"F(\d+)$", str(a.get("id") or ""))
            if m and 1 <= int(m.group(1)) <= len(unclear):
                row, cands = unclear[int(m.group(1)) - 1]
                if str(a.get("section")) in cands:
                    picked[row["id"]] = str(a.get("section"))
    updated = 0
    for row in rows:
        sec = picked.get(row["id"]) or figure_section(at_fig, row["page"], row["label"], end_of.get(row["page"]))
        if sec != row["section_number"] or topic_ids.get(sec) != row["topic_id"]:
            sb.table("textbook_figures").update({"section_number": sec, "topic_id": topic_ids.get(sec)}).eq("id", row["id"]).execute()
            row.update(section_number=sec, topic_id=topic_ids.get(sec))
            updated += 1
    folder = os.path.join(os.path.dirname(DATA_DIR), "textbook_figures")
    os.makedirs(folder, exist_ok=True)
    manifest = [{k: r[k] for k in ("label", "caption", "inner_labels", "page", "section_number", "topic_id", "image_url")} for r in rows]
    json.dump({"chapter_id": chapter_id, "figures": manifest}, open(os.path.join(folder, f"{chapter_id}.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return {"chapter_id": chapter_id, "figures": len(rows), "updated": updated, "placed_by_terra": len(picked),
            "unclear": len(unclear), "usage": usage, "without_section": [r["label"] for r in rows if not r["section_number"]]}


# ======================================================================================================== 7. embeddings
def embed_chunks(chunks: List[Dict[str, Any]], api_key: Optional[str] = None) -> List[List[float]]:
    """Same text as the classic path embeds: the exact chunk + "Formulas: latex (meaning)" + "Key terms: ..."."""
    from backend.services.chunk_verification import embedding_text
    from backend.services.embedding_service import embed_texts_openai
    return embed_texts_openai([embedding_text({**c, "formulas": [{"latex": f["latex"], "meaning": f.get("meaning") or f.get("number") or ""}
                                                                   for f in c.get("formulas") or []] or None}) for c in chunks],
                              api_key=api_key)


# ======================================================================================================== 8. replace classic
def _classic_formulas(forms):
    """textbook_chunks.formulas shape: [{"latex", "meaning"}] (the equation number goes into the meaning)."""
    out = []
    for f in forms or []:
        meaning = f.get("meaning") or ""
        if f.get("number"):
            meaning = f"{meaning} (Eq. {f['number']})".strip()
        out.append({"latex": f["latex"], "meaning": meaning})
    return out or None


def replace_classic_chunks(sb, chapter_id: str, run_id: str, chapter_name: str, model: str, rows: List[Dict[str, Any]],
                           flagged_pages: List[int]) -> Dict[str, Any]:
    """Puts the run's chunks into textbook_chunks (what notes, exemplar answers and video matching read), with every
    column the classic path filled, and deletes the chapter's old rows (embeddings included: they are not kept).
    The old rows are held in memory only while the swap runs, and put back if the insert fails. The chunk report
    (data/chunk_reports/<chapter_id>.json) is rewritten for the new chunks."""
    import hashlib
    old = []
    for i in range(0, 100000, 500):   # held only for an undo if the insert fails
        page = sb.table("textbook_chunks").select("*").eq("chapter_id", chapter_id).range(i, i + 499).execute().data or []
        old += page
        if len(page) < 500:
            break
    reports = os.path.join(os.path.dirname(DATA_DIR), "chunk_reports")
    new = [{"chapter_id": chapter_id, "page_start": r["page_start"], "page_end": r["page_end"], "chunk_text": r["chunk_text"],
            "embedding": r["embedding"], "topic_id": r["topic_id"], "subtopic_id": r["subtopic_id"],
            "section_number": r["section_number"],
            "check_status": "needs-review" if any(p in flagged_pages for p in range(r["page_start"], r["page_end"] + 1)) else "ok",
            "repaired_by": None, "formulas": _classic_formulas(r["formulas"]), "key_terms": r["key_terms"],
            "summary": r.get("summary"), "figures": r["figures"], "enriched_by": model} for r in rows]
    sb.table("textbook_chunks").delete().eq("chapter_id", chapter_id).execute()
    try:
        for i in range(0, len(new), 50):
            sb.table("textbook_chunks").insert(new[i:i + 50]).execute()
    except Exception:
        sb.table("textbook_chunks").delete().eq("chapter_id", chapter_id).execute()
        restore = [{k: v for k, v in r.items() if k != "id"} for r in old]
        for i in range(0, len(restore), 50):
            sb.table("textbook_chunks").insert(restore[i:i + 50]).execute()
        raise
    os.makedirs(reports, exist_ok=True)
    json.dump({"chapter": chapter_name, "status": "ok", "source": "terra", "run_id": run_id, "checked_at": time.strftime("%Y-%m-%d %H:%M"),
               "chunks_out": len(new), "reasons": [], "flagged": [], "sections": {},
               "chunk_subtopics": [{"section": r["section_number"], "md5": hashlib.md5(r["chunk_text"].encode("utf-8")).hexdigest(),
                                    "subtopic_name": None, "subtopic_id": r["subtopic_id"]} for r in new]},
              open(os.path.join(reports, f"{chapter_id}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return {"replaced": len(old), "inserted": len(new)}


def delete_older_runs(sb, chapter_id: str, keep_run: str) -> Dict[str, int]:
    """Only the latest Terra run of a chapter is kept: older runs' chunks (with embeddings) and page copies go."""
    out = {}
    for table in ("textbook_chunks_terra", "textbook_pages"):
        res = sb.table(table).delete().eq("chapter_id", chapter_id).neq("run_id", keep_run).execute()
        out[table] = len(res.data or [])
    return out


def embed_stored_run(chapter_id: str, run_id: Optional[str] = None, api_key: Optional[str] = None) -> Dict[str, Any]:
    """Fill missing embeddings of a stored run (default: the chapter's latest run). Updates rows; deletes nothing."""
    sb = _sb()
    run_id = run_id or latest_run(chapter_id)
    rows = sb.table("textbook_chunks_terra").select("id,chunk_text,formulas,key_terms").eq("chapter_id", chapter_id) \
        .eq("run_id", run_id).is_("embedding", "null").execute().data or []
    vecs = embed_chunks(rows, api_key) if rows else []
    for r, v in zip(rows, vecs):
        sb.table("textbook_chunks_terra").update({"embedding": v}).eq("id", r["id"]).execute()
    return {"chapter_id": chapter_id, "run_id": run_id, "embedded": len(rows)}


# ======================================================================================================== readers
def latest_run(chapter_id: str) -> Optional[str]:
    rows = _sb().table("textbook_chunks_terra").select("run_id").eq("chapter_id", chapter_id) \
        .order("run_id", desc=True).limit(1).execute().data
    return rows[0]["run_id"] if rows else None


def chapter_pages_text(chapter_id: str) -> List[str]:
    """The chapter's pages from its latest Terra run as plain book text (markers and page lines removed, headings
    without "##"/bold, so the classic outline code reads them like PDF text). [] when the chapter has no Terra run."""
    sb = _sb()
    last = sb.table("textbook_pages").select("run_id").eq("chapter_id", chapter_id).order("run_id", desc=True).limit(1).execute().data
    if not last:
        return []
    rows = sb.table("textbook_pages").select("page,text").eq("chapter_id", chapter_id).eq("run_id", last[0]["run_id"]) \
        .order("page").execute().data or []
    out, ended = [], False
    for r in rows:
        lines = []
        for line in strip_marks(r["text"]).splitlines():
            if PAGE_LINE.match(line.strip()):
                continue
            if END_HEAD.match(line.strip()):
                ended = True
                lines.append(line.lstrip("# ").replace("**", "").strip())
                continue
            h = re.match(r"^#{2,4}\s+(.*)$", line)
            # exercise numbers ("## 7.2 Choose ...") keep their "##": as plain "7.2 ..." lines they would look like a
            # contents list to the outline code
            lines.append(h.group(1).replace("**", "").strip() if h and not ended else line)
        out.append("\n".join(lines).strip())
    return out


def latest_chunks(chapter_id: str, columns: str = "*") -> List[Dict[str, Any]]:
    """The chapter's chunks from its latest Terra run, in book order."""
    run = latest_run(chapter_id)
    if not run:
        return []
    return _sb().table("textbook_chunks_terra").select(columns).eq("chapter_id", chapter_id).eq("run_id", run) \
        .order("chunk_index").execute().data or []


# ======================================================================================================== new chapters
TOKENS_PER_PAGE = 8500    # Terra tokens per page for a full run (transcription + gap fill + enrichment), measured
DETECT_PROMPT = """The attached PDF holds the first {k} page(s) of a textbook chapter file; the images are the same pages.
A chapter file may begin with a unit cover page (listing several chapters) or a biography page before the chapter
itself starts. Return only JSON:
{{"chapter_number": <the number of the chapter this file is about, e.g. 7, or null>,
"chapter_title": "<that chapter's title exactly as printed, without the number>",
"start_page": <1-{k}: the page on which that chapter's own text starts (its title page)>,
"chapter_found": <true if one of these pages starts the chapter>,
"book": "<book, part or unit name if printed, else null>"}}"""
DETECT_PAGES = 3
SMALL_WORDS = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to", "with", "its"}


def title_case(s: str) -> str:
    words_ = re.sub(r"\s+", " ", (s or "").strip()).split(" ")
    if not any(c.islower() for c in s or ""):   # printed in capitals: GRAVITATION -> Gravitation
        words_ = [w.lower() for w in words_]
    return " ".join(w if i and w.lower() in SMALL_WORDS else (w[:1].upper() + w[1:]) for i, w in enumerate(words_)
                    ) if words_ != [""] else ""


def _name_key(s: str) -> str:
    return re.sub(r"[^a-z]", "", re.sub(r"^\s*\d+\s*[:.)-]?\s*", "", (s or "").lower()))


def detect_chapter(url: str, model: Optional[str] = None) -> Dict[str, Any]:
    """Number, title and page count of the chapter PDF at `url` (Terra reads page 1 only; cached per URL)."""
    import hashlib
    from backend.services.textbook_service import download_or_load_pdf
    from backend.services.llm_providers import get_chat_client
    model = model or _models()[0]
    cache_dir = os.path.join(DATA_DIR, "detect")
    os.makedirs(cache_dir, exist_ok=True)
    cache = os.path.join(cache_dir, hashlib.sha256(url.encode("utf-8")).hexdigest()[:24] + ".json")
    if os.path.exists(cache):
        return json.load(open(cache, encoding="utf-8"))
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(download_or_load_pdf(url))
    pages = len(doc)
    k = min(DETECT_PAGES, pages)
    dst = pdfium.PdfDocument.new()
    dst.import_pages(doc, list(range(k)))
    pdf_buf = io.BytesIO()
    dst.save(pdf_buf)
    content = [{"type": "file", "file": {"filename": "start.pdf", "file_data": "data:application/pdf;base64," + base64.b64encode(pdf_buf.getvalue()).decode()}}]
    for i in range(k):
        buf = io.BytesIO()
        doc[i].render(scale=1).to_pil().convert("RGB").save(buf, "PNG")
        content.append({"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()}})
    content.append({"type": "text", "text": DETECT_PROMPT.format(k=k)})
    resp = get_chat_client("openai").chat.completions.create(
        model=model, reasoning_effort="low", max_completion_tokens=600, messages=[{"role": "user", "content": content}])
    ans = _json(resp.choices[0].message.content)
    num, start = ans.get("chapter_number"), ans.get("start_page")
    out = {"url": url, "pages": pages, "chapter_number": int(num) if str(num or "").isdigit() else None,
           "chapter_title": (ans.get("chapter_title") or "").strip(), "is_chapter_start": bool(ans.get("chapter_found")),
           "start_page": int(start) if str(start or "").isdigit() and 1 <= int(start) <= k else 1,
           "book": ans.get("book"), "tokens": resp.usage.prompt_tokens + resp.usage.completion_tokens}
    json.dump(out, open(cache, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


def detect_chapters(subject_id: str, urls: List[str]) -> List[Dict[str, Any]]:
    """For each URL: what Terra read on page 1, a proposed chapter name/number, the estimated Terra tokens of a full
    run, and anything a person must decide (the chapter already exists in the subject, the URL is already used)."""
    from backend.services.textbook_service import extract_gdrive_id
    sb = _sb()
    existing = sb.table("chapters").select("id,name,sequence_order,textbook_url").eq("subject_id", subject_id).execute().data or []
    linked = sb.table("chapters").select("id,name,textbook_url,subjects(name)").neq("textbook_url", "").execute().data or []
    same_file = lambda a, b: bool(a and b) and (a.strip() == b.strip() or (extract_gdrive_id(a) and extract_gdrive_id(a) == extract_gdrive_id(b)))  # noqa: E731
    clean = [u.strip() for u in urls if u and u.strip()]
    seen = set()

    def one(url):
        try:
            d = detect_chapter(url)
        except Exception as e:
            return {"url": url, "ok": False, "error": f"{type(e).__name__}: {str(e)[:200]}"}
        name = title_case(d["chapter_title"])
        match = next((c for c in existing if d["chapter_number"] is not None and c.get("sequence_order") == d["chapter_number"]), None) \
            or next((c for c in existing if name and _name_key(c["name"]) == _name_key(name)), None)
        used = [c for c in linked if same_file(c.get("textbook_url"), url)]
        warnings = []
        if not d["is_chapter_start"]:
            warnings.append(f"the chapter's start was not found in the first {DETECT_PAGES} pages")
        elif d.get("start_page", 1) > 1:
            warnings.append(f"the chapter starts on page {d['start_page']}: pages before it (unit cover, biography) are skipped")
        if d["chapter_number"] is None:
            warnings.append("no chapter number found: enter it")
        if used:
            warnings.append("this PDF is already the textbook of: " + ", ".join(f"{c['name']} ({(c.get('subjects') or {}).get('name')})" for c in used))
        return {**d, "ok": True, "name": name, "sequence_order": d["chapter_number"],
                "estimated_tokens": (d["pages"] - d.get("start_page", 1) + 1) * TOKENS_PER_PAGE,
                "existing": {k: match[k] for k in ("id", "name", "sequence_order", "textbook_url")} if match else None,
                "already_linked": [{"id": c["id"], "name": c["name"]} for c in used], "warnings": warnings}

    out = []
    with ThreadPoolExecutor(4) as pool:
        for r in pool.map(one, clean):
            if r.get("url") in seen:
                r = {**r, "ok": False, "error": "the same URL is listed twice"}
            seen.add(r.get("url"))
            out.append(r)
    return out


def create_or_link_chapters(subject_id: str, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """items: {url, name, sequence_order, action: create | use_existing | skip, existing_id}. Creates chapter rows
    (textbook_url = the URL) or sets the URL on the existing chapter a person chose. Returns what was done."""
    sb = _sb()
    done = []
    for it in items:
        action, url = it.get("action"), (it.get("url") or "").strip()
        if action == "skip" or not url:
            done.append({"url": url, "action": "skip"})
            continue
        if action == "use_existing":
            if not it.get("existing_id"):
                raise ValueError(f"'use_existing' needs existing_id ({url})")
            row = sb.table("chapters").update({"textbook_url": url}).eq("id", it["existing_id"]).eq("subject_id", subject_id).execute().data
            if not row:
                raise ValueError(f"chapter {it['existing_id']} is not in this subject")
            done.append({"url": url, "action": "use_existing", "chapter_id": row[0]["id"], "name": row[0]["name"]})
            continue
        name = (it.get("name") or "").strip()
        if not name:
            raise ValueError(f"a name is needed for {url}")
        seq = it.get("sequence_order")
        row = sb.table("chapters").insert({"subject_id": subject_id, "name": name, "textbook_url": url,
                                           "sequence_order": int(seq) if str(seq or "").isdigit() else None}).execute().data[0]
        done.append({"url": url, "action": "create", "chapter_id": row["id"], "name": row["name"]})
    return done


# ======================================================================================================== the run
def run_chapter(chapter_id: str, textbook_url: Optional[str] = None, figures: bool = True, embed: bool = True,
                replace_classic: bool = True, api_key: Optional[str] = None,
                progress: Optional[Callable[[Dict[str, Any]], None]] = None) -> Dict[str, Any]:
    """Everything above for one chapter. Pages are cached in backend/data/terra/<chapter_id>/, so a rerun after a
    failure does not pay Terra again. replace_classic (needs embed): the chunks also replace the chapter's rows in
    textbook_chunks, which notes, exemplar answers and video matching read (old rows backed up first).
    Returns the run summary (also saved as report.json)."""
    from backend.services.chapter_sources import get_chapter_record, load_pdf_pages
    from backend.services.textbook_service import download_or_load_pdf

    def say(stage, pct, msg, **extra):
        if progress:
            progress({"stage": stage, "progress": pct, "message": msg, **extra})

    sb = _sb()
    model, reviewer = _models()
    chapter = get_chapter_record(chapter_id) or {}
    name = (chapter.get("name") or "").strip()
    url = (textbook_url or chapter.get("textbook_url") or "").strip()
    if not url:
        raise TerraRunError(f"Chapter '{name or chapter_id}' has no textbook_url.")
    work = os.path.join(DATA_DIR, chapter_id)
    os.makedirs(os.path.join(work, "pages"), exist_ok=True)
    t0 = time.perf_counter()

    say("downloading", 3, "Loading the textbook PDF...")
    pdf_bytes = download_or_load_pdf(url)
    raw = load_pdf_pages(url)
    if url != (chapter.get("textbook_url") or "").strip():
        # the link opened, so it becomes the chapter's textbook link (notes, classic path and reruns read it)
        sb.table("chapters").update({"textbook_url": url}).eq("id", chapter_id).execute()
    if any(MARK in p for p in raw):
        raise TerraRunError("The PDF's own text contains '@@', the marker symbol; pick another marker first.")
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(pdf_bytes)
    n_pages = len(doc)
    images, pdfs, pngs = {}, {}, {}
    for n in range(1, n_pages + 1):   # all pdfium work before the threads: it is not thread-safe
        images[n] = doc[n - 1].render(scale=SCALE).to_pil().convert("RGB")
        buf = io.BytesIO()
        images[n].save(buf, "PNG")
        pngs[n] = base64.b64encode(buf.getvalue()).decode()
        pdfs[n] = base64.b64encode(_sub_pdf(doc, n)).decode()
    tax = taxonomy(sb, chapter_id)
    keys = {sec for sec, _, _ in tax} | {k for _, _, subs in tax for k, _ in subs}
    tax_text = taxonomy_text(tax)
    try:   # unit cover / biography pages before the chapter's own start are not part of the chapter
        first = detect_chapter(url, model).get("start_page", 1) if n_pages > 1 else 1
    except Exception:
        first = 1
    page_numbers = list(range(first, n_pages + 1))

    say("transcribing", 8, f"Terra is copying {len(page_numbers)} pages (one page per call, {PARALLEL} at a time)"
                           + (f"; pages 1-{first - 1} are a unit cover/biography and are skipped" if first > 1 else "") + "...")
    done = []

    def one(n):
        rec = transcribe_page(model, name, n, pdfs[n], pngs[n], raw[n - 1] if n - 1 < len(raw) else "", tax_text, keys,
                              os.path.join(work, "pages"))
        done.append(n)
        say("transcribing", 8 + int(55 * len(done) / len(page_numbers)), f"Copied {len(done)}/{len(page_numbers)} pages")
        return rec

    with ThreadPoolExecutor(PARALLEL) as pool:
        recs = sorted(pool.map(one, page_numbers), key=lambda r: r["page"])
    flagged = [r["page"] for r in recs if r["problems"]]
    if len(flagged) > max(2, len(page_numbers) // 4):
        raise TerraRunError(f"{len(flagged)} of {len(page_numbers)} pages failed their checks ({flagged}); nothing stored. "
                            f"See backend/data/terra/{chapter_id}/pages/.")
    say("aligning", 64, "Matching the book's headings to the chapter's topics and subtopics...")
    tax, align_report = align_markers(sb, model, chapter_id, name, recs, tax, os.path.join(work, "align.json"))
    run_id = "terra-" + time.strftime("%Y%m%d-%H%M%S")
    for r in recs:   # pages first: the transcription is kept even if a later step fails
        sb.table("textbook_pages").upsert({
            "chapter_id": chapter_id, "page": r["page"], "run_id": run_id, "text": r["text"], "figures": r["figures"],
            "model": r.get("model", model), "check_status": "needs-review" if r["problems"] else "ok",
            "problems": r["problems"] + (["used the PDF text layer instead"] if r.get("fallback") else []),
            "tokens": {"prompt": sum(l["prompt"] for l in r["log"]), "completion": sum(l["completion"] for l in r["log"]),
                       "tries": len(r["log"])}}, on_conflict="chapter_id,page,run_id").execute()

    say("splitting", 66, "Following the topic and subtopic markers across pages...")
    segs = walk(recs)
    segs, fill_report = fill_missing(model, name, segs, tax, os.path.join(work, "fill.json"))
    say("reviewing", 72, "Checking new topics and subtopics with the reviewer model...")
    props = collect_proposals(segs)
    decisions, review_usage = review_proposals(reviewer, name, tax, props, os.path.join(work, "review.json"))
    target, prop_rows = apply_decisions(sb, chapter_id, run_id, reviewer, tax, props, decisions,
                                        numbered_names=numbered_topic_names(sb, chapter_id))
    prop_db = {pid: sb.table("textbook_taxonomy_proposals").insert(row).execute().data[0]["id"] for pid, row in prop_rows}
    key_ids = {k: s["id"] for _, _, subs in tax for k, s in subs}   # the keys the segments carry
    tax = taxonomy(sb, chapter_id)   # picks up created topics/subtopics
    chunks = build_chunks(segs, tax, props, target, key_ids)
    if not chunks:
        raise TerraRunError("The pages produced no chunks.")
    orphans = attach_orphans(sb, chapter_id, chunks, tax)
    if orphans["created"]:
        tax = taxonomy(sb, chapter_id)
    if any(r.get("created_id") for _, r in prop_rows) or orphans["created"]:
        try:   # created topics/subtopics get their name embedding too (video matching reads topic_subtopic_embeddings)
            from backend.services.embedding_service import embed_and_store_topic_subtopic_taxonomy
            embed_and_store_topic_subtopic_taxonomy(chapter_id=chapter_id, api_key=api_key)
        except Exception as e:
            print(f"[terra] topic/subtopic name embeddings skipped: {e}")
    say("enriching", 75, "Writing a summary, key terms and formula meanings for every chunk...")
    enrich = enrich_chunks(model, name, chunks, os.path.join(work, "enrich.json"))

    n_figs = 0
    if figures:
        say("figures", 78, "Cropping and storing the figures...")
        figs = crop_figures(recs, images, os.path.join(work, "figs"))
        n_figs = store_figures(sb, chapter_id, model, figs, os.path.join(work, "figs"), {sec: t["id"] for sec, t, _ in tax})

    vectors = [None] * len(chunks)
    if embed:
        say("embedding", 86, f"Embedding {len(chunks)} chunks...")
        vectors = embed_chunks(chunks, api_key)
    say("storing", 94, "Storing the chunks...")
    rows = [{"chapter_id": chapter_id, "run_id": run_id, "chunk_index": k, "section_number": c["section_number"],
             "topic_id": c["topic_id"], "subtopic_id": c["subtopic_id"], "subtopic_key": c["subtopic_key"],
             "proposal_id": prop_db.get(c["proposal"]), "page_start": c["page_start"], "page_end": c["page_end"],
             "chunk_text": c["chunk_text"], "formulas": c["formulas"], "key_terms": c["key_terms"], "figures": c["figures"],
             "summary": c.get("summary"), "embedding": v, "source_model": model} for k, (c, v) in enumerate(zip(chunks, vectors))]
    for i in range(0, len(rows), 50):
        sb.table("textbook_chunks_terra").insert(rows[i:i + 50]).execute()
    replaced = None
    if replace_classic and embed:
        say("replacing", 97, "Replacing the chapter's chunks in textbook_chunks (old chunks and embeddings are deleted)...")
        replaced = replace_classic_chunks(sb, chapter_id, run_id, name, model, rows, flagged)
    older = delete_older_runs(sb, chapter_id, run_id)
    fig_link = None
    if figures:
        try:   # each figure's section/topic (needs this run's chunks stored: relink reads the latest run)
            fig_link = relink_figures(chapter_id, model)
        except Exception as e:
            fig_link = {"error": str(e)[:200]}

    subs_all = {s["id"]: s["name"] for _, _, subs in tax for _, s in subs}
    covered = {c["subtopic_id"] for c in chunks}
    report = {"chapter_id": chapter_id, "chapter": name, "run_id": run_id, "model": model, "reviewer": reviewer,
              "pages": len(page_numbers), "first_page": first, "pages_flagged": flagged, "pages_fallback": [r["page"] for r in recs if r.get("fallback")],
              "tokens": sum(l["prompt"] + l["completion"] for r in recs for l in r["log"]),
              "align": align_report, "gap_fill": {k: v["result"] for k, v in fill_report.items()},
              "proposals": [{"id": p["id"], "kind": p["kind"], "section": p["section"], "name": p["name"],
                             "decision": (decisions.get(p["id"]) or {}).get("decision"),
                             "final_name": (decisions.get(p["id"]) or {}).get("final_name"),
                             "into": (decisions.get(p["id"]) or {}).get("into"),
                             "status": (decisions.get(p["id"]) or {}).get("status")} for p in props],
              "review_usage": review_usage, "orphans": orphans, "enrich": enrich, "chunks": len(chunks), "embedded": embed,
              "replaced_classic": replaced, "older_runs_deleted": older,
              "chunks_without_subtopic": sum(1 for c in chunks if not c["subtopic_id"] and c["section_number"]),
              "subtopics_without_text": [n for i, n in subs_all.items() if i not in covered], "figures": n_figs,
              "figure_links": fig_link,
              "seconds": round(time.perf_counter() - t0, 1)}
    json.dump(report, open(os.path.join(work, "report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    say("completed", 100, f"{len(chunks)} chunks{' embedded and' if embed else ''} stored, {n_figs} figures (run {run_id})",
        report=report)
    return report
