"""
Text-first reading of NCERT Exemplar PDFs (cheapest path).

1. Page text  -> the PDF's own text layer (pypdf, free). Pages without a usable text layer
                 (photocopies / scans) are OCR'd locally with Tesseract (free).
2. Structure  -> Muse turns the page text into questions (and, for books that print the answer
                 under each question, the answer + solution) with low reasoning effort.
3. Figures    -> Gemini Flash-Lite is called ONLY for pages that hold a figure, and only to return
                 the figure's bounding box; the existing cropper cuts it out with code.

Gemini never reads question text here (unless EXEMPLAR_UNREADABLE_PAGES=gemini is set for scans
full of equations, where OCR is unreliable).
"""

import io
import json
import os
import re
from typing import Any, Callable, Dict, List, Optional, Tuple

TEXT_MODEL_TASK = "exemplar_text"
REASONING_EFFORT = os.getenv("EXEMPLAR_REASONING_EFFORT", "low").strip().lower()
PAGES_PER_CALL = int(os.getenv("EXEMPLAR_TEXT_PAGES_PER_CALL", "3"))
OCR_SCALE = int(os.getenv("EXEMPLAR_OCR_DPI", "250")) / 72
OCR_WORKERS = int(os.getenv("EXEMPLAR_OCR_WORKERS", "4"))
UNREADABLE_PAGES = os.getenv("EXEMPLAR_UNREADABLE_PAGES", "ocr").strip().lower()  # ocr | gemini
MIN_PAGE_CHARS = 150

ProgressFn = Optional[Callable[[Dict[str, Any]], None]]

STRUCTURE_PROMPT = """Below is the text of pages {start}-{end} of an NCERT Exemplar chapter (from the PDF text layer or OCR,
so spacing and symbols may be imperfect). Each page starts with a line "=== Page N ===".
Text after "=== Continues on next page ===" is ONLY context for a question that runs over the page break:
do not start new questions from it.

Extract EVERY question that starts on pages {start}-{end}, in order, as a JSON array of objects:
- "number": as printed ("Q. 12" -> "12", "3.12" -> "3.12").
- "section": the heading it sits under ("MCQ", "MCQ II", "Very Short Answer", "Short Answer", "Long Answer"...).
- "kind": "single" (one correct option), "multiple" (one or more correct options) or "subjective".
- "text": the full question stem only, without options and without the answer. Keep sub-parts (a), (b) in the text.
  Repair broken spacing/words. Write mathematics in LaTeX inside $...$.
- "options": option texts in order WITHOUT their (a)/(b) labels; [] for subjective questions.
- "has_figure": true if the question needs a figure, diagram, graph or table image to be answered
  (look for "figure", "fig.", "diagram", "shown", "given below", "graph"); "figure_description": a few words.
- "page": the page number the question starts on (for figures: the page where the figure is printed).
{answer_rules}
Skip chapter titles, section headings, "Thinking Process" labels on their own and page headers/footers.
Return ONLY the JSON array."""

INLINE_ANSWER_RULES = """- "answer": the printed answer for this question, exactly as given after "Ans."/"Answer"/"Sol." (e.g. "(a)",
  "(a), (c)", "20 m/s", or the full answer text for subjective questions). "" if none is printed.
- "solution": the printed explanation/solution/thinking process that follows the answer (verbatim, tidy spacing), else "".
"""
NO_ANSWER_RULES = """- Do NOT include answers, hints or solutions in any field."""

ANSWER_FILE_PROMPT = """Below is the text of pages {start}-{end} of the NCERT Exemplar ANSWERS book (text layer or OCR).
Each page starts with "=== Page N ===". These pages may contain the end of one chapter's answers and the start of another's.
Return a JSON array, one object per printed answer entry:
{{"chapter_heading": the chapter heading in force for that entry ("UNKNOWN" before the first heading on these pages),
  "number": question number as printed ("3.12" or "12"),
  "answer": the final answer as printed (option letters like "(b)", a value with units, or a short statement),
  "solution": the printed hint/solution text if any (LaTeX in $...$), else ""}}
Only transcribe what is printed. Return ONLY the JSON array."""

FIGURE_BOX_PROMPT = """This is page {page} of an NCERT Exemplar chapter. It contains the figures needed by these questions:
{wanted}
For EACH question listed, return the bounding box of ITS figure/diagram/graph (only the figure and its labels,
not the question text) as [ymin, xmin, ymax, xmax] normalised to 0-1000. If you cannot find it, return [].
Return ONLY JSON: [{{"number": "...", "figure_box": [ymin, xmin, ymax, xmax]}}]"""

FIGURE_BOX_SCHEMA = {
    "type": "ARRAY",
    "items": {"type": "OBJECT",
              "properties": {"number": {"type": "STRING"}, "figure_box": {"type": "ARRAY", "items": {"type": "NUMBER"}}},
              "required": ["number", "figure_box"]},
}


# ---------------------------------------------------------------------------
# Page text: text layer first, local OCR for scans
# ---------------------------------------------------------------------------

def clean_page_text(text: str) -> str:
    text = (text or "").replace("\u25a1", " ").replace("\u00a0", " ").replace("\x00", "")
    text = re.sub(r"/c\d{2,3}", " ", text)  # icon-font glyph names leaked by some PDFs
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def page_is_usable(text: str) -> bool:
    """False for scans (no text layer) and for pages whose text layer is mostly garbage."""
    t = text or ""
    if len(t.strip()) < MIN_PAGE_CHARS:
        return False
    letters = sum(c.isalpha() for c in t)
    words = re.findall(r"[A-Za-z]{3,}", t)
    return letters / max(1, len(t)) > 0.45 and len(words) >= 20


def ocr_pages(pdf_bytes: bytes, page_numbers: List[int]) -> Dict[int, str]:
    """Local Tesseract OCR (free). Returns {} if Tesseract is unavailable."""
    if not page_numbers:
        return {}
    try:
        import pytesseract
        import pypdfium2 as pdfium
        exe = os.getenv("TESSERACT_CMD") or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if os.path.exists(exe):
            pytesseract.pytesseract.tesseract_cmd = exe
        from concurrent.futures import ThreadPoolExecutor
        pdf = pdfium.PdfDocument(pdf_bytes)
        try:
            images = {n: pdf[n - 1].render(scale=OCR_SCALE).to_pil().convert("L") for n in page_numbers}
        finally:
            pdf.close()
        # Tesseract runs as a subprocess, so threads give real parallelism.
        with ThreadPoolExecutor(max_workers=OCR_WORKERS) as ex:
            texts = ex.map(lambda n: (n, pytesseract.image_to_string(images[n], config="--psm 6")), images)
            return dict(texts)
    except Exception as e:
        print(f"[Exemplar Text] OCR unavailable: {e}")
        return {}


def read_page_texts(pdf_bytes: bytes, progress: ProgressFn = None) -> Tuple[List[str], Dict[str, Any]]:
    """Per-page text for the whole PDF plus a report of how each page was read."""
    import pypdf
    reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    texts = []
    for p in reader.pages:
        try:
            texts.append(clean_page_text(p.extract_text() or ""))
        except Exception:
            texts.append("")
    unreadable = [i + 1 for i, t in enumerate(texts) if not page_is_usable(t)]
    report = {"pages": len(texts), "text_layer": len(texts) - len(unreadable), "ocr": [], "vision": []}
    if unreadable and UNREADABLE_PAGES != "gemini":
        if progress:
            progress({"message": f"OCR on {len(unreadable)} scanned page(s) (local Tesseract, free)..."})
        for n, t in ocr_pages(pdf_bytes, unreadable).items():
            t = clean_page_text(t)
            if page_is_usable(t):
                texts[n - 1] = t
                report["ocr"].append(n)
    report["vision"] = [n for n in unreadable if n not in report["ocr"]]
    return texts, report


# ---------------------------------------------------------------------------
# Muse structuring
# ---------------------------------------------------------------------------

def _muse_json(system: str, user: str, action: str, model_name: Optional[str] = None) -> List[Dict[str, Any]]:
    import json_repair
    from backend.services.llm_providers import get_chat_client, provider_for_model
    from backend.services.llm_generation_service import clean_json_text
    from backend.services.model_registry import get_task_model
    from backend.services.token_logger import log_token_usage

    model = get_task_model(TEXT_MODEL_TASK, model_name)
    provider = provider_for_model(model)
    client = get_chat_client(provider)
    effort = REASONING_EFFORT if provider in ("meta", "openai") else ""
    last: Optional[Exception] = None
    for attempt in range(3):
        try:
            extra = {"reasoning_effort": effort} if effort else {}
            resp = client.chat.completions.create(
                model=model, temperature=0, **extra,
                messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
            log_token_usage(action=action, model_name=model, items_count=1, response_obj=resp)
            parsed = json_repair.repair_json(clean_json_text(resp.choices[0].message.content or ""), return_objects=True)
            if isinstance(parsed, dict):
                parsed = next((v for v in parsed.values() if isinstance(v, list)), [])
            return [p for p in parsed if isinstance(p, dict)] if isinstance(parsed, list) else []
        except Exception as e:
            last = e
            if effort and "reasoning" in str(e).lower():
                effort = ""
    raise RuntimeError(f"{action} failed: {last}")


def _windows(texts: List[str], pages: List[int]) -> List[Tuple[int, int, str]]:
    """Consecutive page windows (only over readable pages), each with the next page's head as context."""
    wins, i = [], 0
    pages = sorted(pages)
    while i < len(pages):
        chunk = [pages[i]]
        while len(chunk) < PAGES_PER_CALL and i + len(chunk) < len(pages) and pages[i + len(chunk)] == chunk[-1] + 1:
            chunk.append(pages[i + len(chunk)])
        body = "\n\n".join(f"=== Page {n} ===\n{texts[n - 1]}" for n in chunk)
        nxt = chunk[-1] + 1
        if nxt <= len(texts) and texts[nxt - 1]:
            body += f"\n\n=== Continues on next page ===\n{texts[nxt - 1][:1500]}"
        wins.append((chunk[0], chunk[-1], body))
        i += len(chunk)
    return wins


def structure_questions(texts: List[str], pages: List[int], inline_answers: bool,
                        model_name: Optional[str] = None, progress: ProgressFn = None) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    wins = _windows(texts, pages)
    rules = INLINE_ANSWER_RULES if inline_answers else NO_ANSWER_RULES
    section = ""
    for k, (start, end, body) in enumerate(wins, 1):
        if progress:
            progress({"message": f"Structuring question pages {start}-{end} ({k}/{len(wins)})..."})
        prompt = STRUCTURE_PROMPT.format(start=start, end=end, answer_rules=rules)
        if section:
            prompt += (f'\nThe section heading in force at the start of page {start} is "{section}" '
                       "(printed on an earlier page): use it until a new heading appears.")
        for e in _muse_json("You digitise exam question books into strict JSON.", prompt + "\n\n" + body,
                            "Exemplar Questions (text)", model_name):
            try:
                e["page"] = int(e.get("page") or start)
            except (TypeError, ValueError):
                e["page"] = start
            if not start <= e["page"] <= end + 1:
                e["page"] = start
            e["_window"] = k
            items.append(e)
            section = str(e.get("section") or section)
    return items


def structure_answers(texts: List[str], pages: List[int], model_name: Optional[str] = None,
                      progress: ProgressFn = None) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    wins = _windows(texts, pages)
    for k, (start, end, body) in enumerate(wins, 1):
        if progress:
            progress({"message": f"Structuring answer pages {start}-{end} ({k}/{len(wins)})..."})
        for e in _muse_json("You digitise exam answer keys into strict JSON.",
                            ANSWER_FILE_PROMPT.format(start=start, end=end) + "\n\n" + body,
                            "Exemplar Answers (text)", model_name):
            e.setdefault("page", start)
            e["_window"] = k
            items.append(e)
    return items


# ---------------------------------------------------------------------------
# Gemini Flash-Lite: figure coordinates only
# ---------------------------------------------------------------------------

def locate_figures(items: List[Dict[str, Any]], page_paths: List[str], api_key: Optional[str] = None,
                   progress: ProgressFn = None) -> int:
    """One small call per page that holds figures; fills figure_box on the items. Returns calls made."""
    from google.genai import types
    from backend.services.exemplar_service import _gemini_json

    by_page: Dict[int, List[Dict[str, Any]]] = {}
    for it in items:
        if it.get("has_figure") and not it.get("figure_box"):
            try:
                p = int(it.get("page") or 0)
            except (TypeError, ValueError):
                p = 0
            if 1 <= p <= len(page_paths):
                by_page.setdefault(p, []).append(it)
    calls = 0
    for n, (page, wanted) in enumerate(sorted(by_page.items()), 1):
        if progress:
            progress({"message": f"Locating figures on page {page} ({n}/{len(by_page)}, Gemini Flash-Lite)..."})
        with open(page_paths[page - 1], "rb") as f:
            parts = [types.Part.from_bytes(data=f.read(), mime_type="image/jpeg")]
        listing = "\n".join(f"- Q{w.get('number')}: {w.get('figure_description') or 'figure'}" for w in wanted)
        try:
            boxes = _gemini_json(parts, FIGURE_BOX_PROMPT.format(page=page, wanted=listing), FIGURE_BOX_SCHEMA,
                                 api_key, "Exemplar Figure Boxes")
            calls += 1
        except Exception as e:
            for w in wanted:
                w["figure_error"] = f"figure box lookup failed: {e}"
            continue
        found = {re.sub(r"\D", "", str(b.get("number") or "")) or str(b.get("number")): b.get("figure_box") for b in boxes}
        for w in wanted:
            box = found.get(re.sub(r"\D", "", str(w.get("number") or "")) or str(w.get("number")))
            if isinstance(box, list) and len(box) == 4:
                w["figure_box"] = box
    return calls
