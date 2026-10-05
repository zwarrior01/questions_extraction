"""
Can GPT-5.6 Terra replace PDF text extraction for textbook chunking?

Terra reads the chapter PDF directly (file input) and transcribes it as marked-up text. Code then scores it against
what we trust today: the code outline (passed completeness) and the stored, verified textbook_chunks
(pdfium text + Muse repairs that code checked). Answers are cached in out/, so scoring can be re-run for free.

python experiments/terra_extract/run.py [gravitation|breathing]   # call Terra (once, cached) + score
"""
import base64
import difflib
import json
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))

MODEL = "gpt-5.6-terra"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
CHAPTERS = [   # chapters whose current chunks passed review: hard maths, clean maths, tables, biology
    {"key": "gravitation", "id": "002ac91b-31ff-47fa-8e9e-8c008f559dcc", "pdf": "1KkWj_vW2doD7fIhNnzv41arkf9JkET8L", "seq": 7},
    {"key": "rotation", "id": "947d3c10-b14d-41c0-a23c-59db601bf2be", "pdf": "1ppmdQl39Ne7uTGRoOcgyzOA0dsZe_DzY", "seq": 6},
    {"key": "straight_line", "id": "f4639796-d4a8-49ff-b761-032cde9d4ee2", "pdf": "1ytGzFB8HK2vtNlDyCHxtlpKc4WNwv_w_", "seq": 2},
    {"key": "units", "id": "22a92853-a286-4b55-bbe4-5af14603ecc7", "pdf": "1QpTk00uSFetuKVLfdU6I8kFVzeksOFtP", "seq": 1},
    {"key": "breathing", "id": "5f1c07b3-fc18-47a3-9f5b-827f6b231535", "pdf": "1DZDrXMg98v6IK0Nw44bjOPMFlcyJ9mOt", "seq": 14},
    {"key": "classification", "id": "1d2be7d4-68f4-4734-9583-f72f2d553df1", "pdf": "1j8XXJLH8BdgOxK5THrpRMx53apQWUL45", "seq": 2},
]

PROMPT = """Transcribe this NCERT textbook chapter EXACTLY, word for word, in reading order. Do not summarise, shorten,
reword, correct or add anything. Rules:
- Before the text of each PDF page write a line: <<<PAGE n>>> (n = 1 for the first page of this PDF).
- Numbered section headings as "## 7.3 TITLE" and sub-section headings as "### 7.3.1 Title", exactly as printed.
  SUMMARY, POINTS TO PONDER, EXERCISES as "## SUMMARY" etc.
- Every mathematical expression in LaTeX between $...$ (display equations between $$...$$ followed by the printed
  equation number, e.g. $$F = G\\frac{m_1 m_2}{r^2}$$ (7.5)). Bold vector letters as \\mathbf{r}.
- Figures: one line [Figure 7.1: caption text] where the caption is printed; do not describe the picture.
  Text written inside a figure (labels) is NOT transcribed.
- Tables as markdown tables. Boxed side notes / "examples" are transcribed where they appear, as printed.
- Skip running headers/footers ("Reprint 2026-27", page numbers, chapter name at the page top).
Output only the transcription."""


def call_terra(ch, run=1):
    path = os.path.join(OUT, f"{ch['key']}.terra{'' if run == 1 else run}.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from backend.services.llm_providers import get_chat_client
    pdf = open(os.path.join(ROOT, "backend", "data", ch["pdf"] + ".pdf"), "rb").read()
    t0 = time.perf_counter()
    resp = get_chat_client("openai").chat.completions.create(
        model=MODEL, reasoning_effort="low", max_completion_tokens=64000,
        messages=[{"role": "user", "content": [
            {"type": "file", "file": {"filename": ch["key"] + ".pdf",
                                      "file_data": "data:application/pdf;base64," + base64.b64encode(pdf).decode()}},
            {"type": "text", "text": PROMPT}]}])
    u = resp.usage
    rec = {"text": resp.choices[0].message.content or "", "finish": resp.choices[0].finish_reason,
           "seconds": round(time.perf_counter() - t0, 1),
           "usage": {"prompt": u.prompt_tokens, "completion": u.completion_tokens,
                     "reasoning": getattr(getattr(u, "completion_tokens_details", None), "reasoning_tokens", None),
                     "total": u.total_tokens}}
    os.makedirs(OUT, exist_ok=True)
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rec


BATCH_PAGES = 4
MIN_PAGE_RATIO = 0.6   # a transcribed page shorter than this share of the PDF text-layer page = cut off


def _sub_pdf(pdf_path, first, last):
    import pypdfium2 as pdfium
    src, dst = pdfium.PdfDocument(pdf_path), pdfium.PdfDocument.new()
    dst.import_pages(src, list(range(first - 1, last)))
    import io
    buf = io.BytesIO()
    dst.save(buf)
    return buf.getvalue()


def page_texts(text):
    parts = re.split(r"<<<PAGE (\d+)>>>", text)
    return {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}


def batch_problems(text, first, last, raw_pages):
    """Code gate for one batch: every page marker back, and no page much shorter than its text layer."""
    got, problems = page_texts(text), []
    for n in range(first, last + 1):
        ref = len(re.sub(r"\s", "", raw_pages[n - 1]))
        mine = len(re.sub(r"\s|\$", "", got.get(n, "")))
        if n not in got:
            problems.append(f"page {n} missing")
        elif ref > 400 and mine < MIN_PAGE_RATIO * ref:
            problems.append(f"page {n} short ({mine}/{ref} chars)")
    return problems


def call_terra_batched(ch, tries=3):
    """BATCH_PAGES pages per call, each batch checked by code and retried when cut off (whole-chapter calls were
    silently cut off in 2 of 7 runs). Saved as <key>.terrab.json."""
    path = os.path.join(OUT, f"{ch['key']}.terrab.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from backend.services.chapter_sources import load_pdf_pages
    from backend.services.llm_providers import get_chat_client
    pdf_path = os.path.join(ROOT, "backend", "data", ch["pdf"] + ".pdf")
    raw = load_pdf_pages(pdf_path)
    client, t0 = get_chat_client("openai"), time.perf_counter()

    # split up front: pdfium is not thread-safe
    pieces = {f: base64.b64encode(_sub_pdf(pdf_path, f, min(len(raw), f + BATCH_PAGES - 1))).decode()
              for f in range(1, len(raw) + 1, BATCH_PAGES)}

    def one(first):
        last = min(len(raw), first + BATCH_PAGES - 1)
        data = pieces[first]
        prompt = PROMPT.replace("(n = 1 for the first page of this PDF)",
                                f"(this PDF holds pages {first} to {last} of the chapter: number them {first}..{last})")
        log = []
        for attempt in range(tries):
            resp = client.chat.completions.create(
                model=MODEL, reasoning_effort="low", max_completion_tokens=32000,
                messages=[{"role": "user", "content": [
                    {"type": "file", "file": {"filename": f"{ch['key']}_{first}.pdf", "file_data": "data:application/pdf;base64," + data}},
                    {"type": "text", "text": prompt}]}])
            text, u = resp.choices[0].message.content or "", resp.usage
            probs = batch_problems(text, first, last, raw)
            log.append({"attempt": attempt + 1, "problems": probs, "prompt": u.prompt_tokens, "completion": u.completion_tokens})
            if not probs:
                break
        return {"first": first, "last": last, "text": text, "log": log}

    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as pool:
        batches = list(pool.map(one, range(1, len(raw) + 1, BATCH_PAGES)))
    rec = {"text": "\n\n".join(b["text"].strip() for b in batches), "finish": "batched",
           "seconds": round(time.perf_counter() - t0, 1), "batches": [{k: b[k] for k in ("first", "last", "log")} for b in batches],
           "usage": {"prompt": sum(l["prompt"] for b in batches for l in b["log"]),
                     "completion": sum(l["completion"] for b in batches for l in b["log"]), "reasoning": None}}
    rec["usage"]["total"] = rec["usage"]["prompt"] + rec["usage"]["completion"]
    rec["unresolved"] = [p for b in batches for p in b["log"][-1]["problems"]]
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rec


def prose_words(s):
    """Lower-case words of 2+ letters, LaTeX commands and markup removed: compares wording, not formula format."""
    s = re.sub(r"\$\$.*?\$\$|\$[^$]*\$", " ", s, flags=re.S)        # maths compared separately
    s = re.sub(r"\\[a-zA-Z]+", " ", s)
    s = re.sub(r"<<<PAGE \d+>>>|^#+ ", " ", s, flags=re.M)
    return re.findall(r"[a-z]{2,}", s.lower())


def stored_chunks(ch):
    from backend.services.supabase_service import get_supabase_client
    rows = get_supabase_client().table("textbook_chunks").select("chunk_text,section_number,page_start,check_status,formulas") \
        .eq("chapter_id", ch["id"]).execute().data or []
    rows.sort(key=lambda r: ([int(x) for x in re.findall(r"\d+", r.get("section_number") or "")] or [999], r["page_start"] or 0))
    return rows


def dedupe_overlap(rows):
    """Stored chunks overlap by ~150 chars: drop each chunk's leading words already at the end of the previous one."""
    out = []
    for r in rows:
        w = prose_words(r["chunk_text"])
        if out:
            tail = out[-60:]
            best = 0
            for k in range(min(len(w), 60), 3, -1):
                if tail[-k:] == w[:k]:
                    best = k
                    break
            w = w[best:]
        out += w
    return out


def score(ch, rec):
    from backend.services.chapter_sources import load_pdf_pages
    from backend.services.textbook_outline import build_outline, completeness
    t = rec["text"]
    rep = {"chapter": ch["key"], "finish": rec["finish"], "seconds": rec["seconds"], "usage": rec["usage"]}
    # 1. outline
    pages = load_pdf_pages(os.path.join(ROOT, "backend", "data", ch["pdf"] + ".pdf"))
    outline = build_outline("\n\n".join(pages), ch["seq"])
    code_secs = [(s["number"], s["title"]) for s in outline["sections"] if s["start"] is not None]
    terra_secs = re.findall(r"(?m)^##\s+(\d{1,2}\.\d{1,2})\s+(.+)$", t)
    terra_subs = re.findall(r"(?m)^###\s+(\d{1,2}\.\d{1,2}\.\d{1,2})\s+(.+)$", t)
    code_subs = [x["number"] for s in outline["sections"] for x in s["subsections"]]
    rep["outline"] = {"code_sections": [n for n, _ in code_secs], "terra_sections": [n for n, _ in terra_secs],
                      "missing_in_terra": sorted({n for n, _ in code_secs} - {n for n, _ in terra_secs}),
                      "extra_in_terra": sorted({n for n, _ in terra_secs} - {n for n, _ in code_secs}),
                      "code_subsections": code_subs, "terra_subsections": [n for n, _ in terra_subs],
                      "code_completeness": completeness(outline)["complete"]}
    rep["pages_marked"] = len(re.findall(r"<<<PAGE \d+>>>", t))
    rep["pdf_pages"] = len(pages)
    # 2. wording vs the verified stored chunks (ground truth) and vs the raw pdfium text
    truth = dedupe_overlap(stored_chunks(ch))
    raw = prose_words("\n".join(pages))
    tw = prose_words(t)
    for name, ref in (("vs_verified_chunks", truth), ("vs_raw_pdf_text", raw)):
        sm = difflib.SequenceMatcher(None, ref, tw, autojunk=False)
        same = sum(b.size for b in sm.get_matching_blocks())
        ops = [o for o in sm.get_opcodes() if o[0] != "equal"]
        missing = [" ".join(ref[i1:i2]) for tag, i1, i2, j1, j2 in ops if tag in ("delete", "replace") and i2 - i1 >= 6]
        added = [" ".join(tw[j1:j2]) for tag, i1, i2, j1, j2 in ops if tag in ("insert", "replace") and j2 - j1 >= 6]
        rep[name] = {"ref_words": len(ref), "terra_words": len(tw), "recall": round(same / max(1, len(ref)), 4),
                     "precision": round(same / max(1, len(tw)), 4),
                     "missing_runs_6plus": len(missing), "added_runs_6plus": len(added),
                     "missing_examples": [m[:160] for m in sorted(missing, key=len, reverse=True)[:8]],
                     "added_examples": [a[:160] for a in sorted(added, key=len, reverse=True)[:8]]}
    # 3. maths
    rep["maths"] = {"terra_inline": len(re.findall(r"(?<!\$)\$[^$\n]+\$(?!\$)", t)),
                    "terra_display": len(re.findall(r"\$\$.+?\$\$", t, flags=re.S)),
                    "equation_numbers": sorted(set(re.findall(r"\(\s*(%d\.\d+)\s*\)" % ch["seq"], t)), key=lambda x: float(x.split(".")[1])),
                    "pdf_equation_numbers": sorted(set(re.findall(r"\(\s*(%d\.\d+)\s*\)" % ch["seq"], "\n".join(pages))), key=lambda x: float(x.split(".")[1]))}
    rep["figures"] = re.findall(r"\[Figure ([\d.]+)", t)
    rep["leftover_garble"] = len(re.findall("[-�]", t))
    return rep


if __name__ == "__main__":
    reports = []
    keys = [a for a in sys.argv[1:] if not a.startswith("--")] or ["gravitation"]
    run = 2 if "--repeat" in sys.argv else "b" if "--batched" in sys.argv else 1
    from concurrent.futures import ThreadPoolExecutor
    chs = [c for c in CHAPTERS if c["key"] in keys or "all" in keys]
    if run == "b":
        recs = [call_terra_batched(c) for c in chs]   # chapters one by one, a chapter's batches in parallel
    else:
        with ThreadPoolExecutor(4) as pool:
            recs = list(pool.map(lambda c: call_terra(c, run), chs))
    for ch, rec in zip(chs, recs):
        print(ch["key"], rec["finish"], rec["usage"], rec["seconds"], "s", flush=True)
        rep = score(ch, rec)
        json.dump(rep, open(os.path.join(OUT, f"score_{ch['key']}{'' if run == 1 else run}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        reports.append(rep)
    for r in reports:
        print(r["chapter"], r["finish"], "sections", r["outline"]["missing_in_terra"], r["outline"]["extra_in_terra"],
              "pages", r["pages_marked"], "/", r["pdf_pages"], "recall_raw", r["vs_raw_pdf_text"]["recall"],
              "precision_raw", r["vs_raw_pdf_text"]["precision"], "eq", len(r["maths"]["equation_numbers"]), "/",
              len(r["maths"]["pdf_equation_numbers"]), "garble", r["leftover_garble"])
