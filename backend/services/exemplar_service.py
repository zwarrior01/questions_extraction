"""
NCERT Exemplar import pipeline.

For a chapter row (``chapters.exemplar_questions`` / ``chapters.exemplar_answers``):

1. Question PDF  -> Gemini reads the PDF natively (page windows, ~258 tokens/page)
                    and returns structured questions with their printed numbers.
2. Answer PDFs   -> the chapter's own answer PDF is parsed; NCERT answer files are
                    split arbitrarily, so a chapter's answers can start in the
                    PREVIOUS chapter's file or continue into the NEXT chapter's file.
                    Every answer entry is tagged with the chapter heading in force
                    when it was printed, and neighbouring files are fetched only
                    when answers are still missing. Extractions are cached per file,
                    so a neighbour's file is never paid for twice.
3. Merge         -> answers are attached by question number (chapter prefix aware,
                    e.g. "3.12" / "12"), option letters are mapped to option text.
4. Enrich        -> one compact Meta call per 8 questions writes the structured
                    explanation (grounded on the official answer), difficulty,
                    keywords and the subtopic key.
   Figures       -> question pages are rendered to images and the same Gemini
                    Flash(-Lite) call returns figure_box coordinates; the existing
                    cropper (backend/services/cropper.py) cuts the figure out and
                    uploads it, and the URL is stored on the question.
5. Stage         -> rows land in staged_questions (session ``exemplar_<chapter>``).
                    Nothing is generated except the explanation (which is written to
                    reach the official answer), so NO Gemini verification is spent:
                    questions passing the free local checks are staged as verified
                    ("official key"); missing answers, failed crops, explainer
                    disputes or local-check failures are parked for human review.
"""

import hashlib
import io
import json
import os
import re
from difflib import SequenceMatcher
from typing import Any, Callable, Dict, List, Optional, Tuple

from backend.services.chapter_sources import (
    DATA_DIR, get_chapter_record, get_subject_chapters, load_pdf_bytes, exemplar_session_id,
)
from backend.services.taxonomy_resolver import (
    load_chapter_catalog, format_catalog_for_prompt, resolve_subtopic_id, lexical_classify,
    question_text_for_matching, dedupe_ids,
)

# Same Flash-Lite family the Extraction Wizard uses for figure_box detection.
EXEMPLAR_MODEL = os.getenv("EXEMPLAR_MODEL", "gemini-3.5-flash-lite")
EXEMPLAR_FALLBACK_MODELS = ["gemini-2.5-flash-lite", "gemini-2.5-flash"]
EXEMPLAR_PAGES_PER_CALL = int(os.getenv("EXEMPLAR_PAGES_PER_CALL", "4"))
PAGE_RENDER_SCALE = float(os.getenv("EXEMPLAR_RENDER_SCALE", "2.0"))  # ~144 dpi
EXTRACTION_CACHE_DIR = os.path.join(DATA_DIR, "exemplar_cache")
ENRICH_BATCH_SIZE = 8
LETTERS = "ABCDEFGH"

ProgressFn = Optional[Callable[[Dict[str, Any]], None]]

QUESTION_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "number": {"type": "STRING"},
            "section": {"type": "STRING"},
            "kind": {"type": "STRING"},
            "text": {"type": "STRING"},
            "options": {"type": "ARRAY", "items": {"type": "STRING"}},
            "has_figure": {"type": "BOOLEAN"},
            "figure_description": {"type": "STRING"},
            "figure_box": {"type": "ARRAY", "items": {"type": "NUMBER"}},
            "page": {"type": "INTEGER"},
        },
        "required": ["number", "kind", "text"],
    },
}

ANSWER_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "chapter_heading": {"type": "STRING"},
            "number": {"type": "STRING"},
            "answer": {"type": "STRING"},
            "solution": {"type": "STRING"},
        },
        "required": ["chapter_heading", "number", "answer"],
    },
}

QUESTION_PROMPT = """You are digitising pages {start}-{end} of an NCERT Exemplar QUESTIONS chapter.
The page images are given in order; each is preceded by its label "Page N".
Extract EVERY question that starts on these pages, in order.
- number: exactly as printed (e.g. "3.12"). Keep sub-parts (a), (b) inside the text of the same question.
- section: the heading it sits under (e.g. "MCQ I", "MCQ II", "Very Short Answer", "Short Answer", "Long Answer").
- kind: "single" (MCQ I, one correct option), "multiple" (MCQ II, one or more correct), or "subjective".
- text: the full stem only (no options, no answers). Write ALL mathematics in LaTeX inside $...$.
- options: option texts in order WITHOUT their (a)/(b) labels, LaTeX in $...$; [] for subjective.
- has_figure: true if the question depends on a figure/graph/diagram; describe it briefly in figure_description.
- figure_box: when has_figure is true, the figure's bounding box on ITS page image as [ymin, xmin, ymax, xmax]
  normalised to 0-1000 (box only the figure, not the question text); [] otherwise.
- page: the "Page N" label of the image the question starts on (for figures: the page the figure is on).
Skip chapter introductions, section headings and any answers/hints. If a question continues beyond page {end}, include the text visible here."""

ANSWER_PROMPT = """You are digitising pages {start}-{end} of the NCERT Exemplar ANSWERS book. These pages may contain
the end of one chapter's answers and the start of another's.
For EVERY answer entry output:
- chapter_heading: the chapter heading in force for that entry (e.g. "Chapter 3 Motion in a Plane").
  Use "UNKNOWN" for entries printed before the first chapter heading on these pages.
- number: the question number exactly as printed (e.g. "3.12" or "12").
- answer: the final answer as printed: option letters like "(b)" or "(a), (c)", a value with units, or a short statement.
- solution: the printed hint/solution text if any (LaTeX in $...$), else "".
Do not invent answers; only transcribe what is printed."""


# ---------------------------------------------------------------------------
# Gemini PDF extraction (cached per file + page window)
# ---------------------------------------------------------------------------

def split_pdf(pdf_bytes: bytes, pages_per_part: int = EXEMPLAR_PAGES_PER_CALL) -> List[Tuple[int, int, bytes]]:
    """Splits a PDF into (start_page, end_page, bytes) windows (1-indexed, inclusive)."""
    import pypdf
    reader = pypdf.PdfReader(io.BytesIO(pdf_bytes))
    total = len(reader.pages)
    parts = []
    for start in range(0, total, pages_per_part):
        writer = pypdf.PdfWriter()
        end = min(total, start + pages_per_part)
        for i in range(start, end):
            writer.add_page(reader.pages[i])
        buf = io.BytesIO()
        writer.write(buf)
        parts.append((start + 1, end, buf.getvalue()))
    return parts


def _gemini_json(parts: Any, prompt: str, schema: Dict[str, Any], api_key: Optional[str], action: str,
                 model_name: Optional[str] = None) -> List[Dict[str, Any]]:
    """``parts`` is PDF bytes or a list of google.genai Part/str objects."""
    import json_repair
    from google.genai import types
    from backend.services.verification_batch_service import get_gemini_client
    from backend.services.token_logger import log_token_usage

    client = get_gemini_client(api_key)
    config = types.GenerateContentConfig(response_mime_type="application/json", response_schema=schema, temperature=0)
    if isinstance(parts, (bytes, bytearray)):
        parts = [types.Part.from_bytes(data=bytes(parts), mime_type="application/pdf")]
    contents = list(parts) + [prompt]
    last_err: Optional[Exception] = None
    from backend.services.model_registry import get_task_model, get_task_fallback
    chosen = get_task_model("exemplar_read", model_name)
    chain = [chosen, get_task_fallback("exemplar_read")] + EXEMPLAR_FALLBACK_MODELS
    for model in dict.fromkeys(m for m in chain if m):
        try:
            resp = client.models.generate_content(model=model, contents=contents, config=config)
            log_token_usage(action=action, model_name=model, items_count=1, response_obj=resp)
            parsed = json_repair.repair_json(resp.text or "[]", return_objects=True)
            return [p for p in parsed if isinstance(p, dict)] if isinstance(parsed, list) else []
        except Exception as e:
            print(f"[Exemplar] {action} failed on '{model}': {e}")
            last_err = e
    raise RuntimeError(f"{action} failed: {last_err}")


def _file_key(url: str) -> str:
    from backend.services.textbook_service import extract_gdrive_id
    return extract_gdrive_id(url) or hashlib.sha256(url.encode("utf-8")).hexdigest()[:24]


def render_pdf_pages(pdf_bytes: bytes, file_key: str, scale: float = PAGE_RENDER_SCALE) -> List[str]:
    """Renders every PDF page to a JPEG (cached under static/uploads) and returns the paths."""
    import pypdfium2 as pdfium
    from backend.services.cropper import STATIC_DIR

    out_dir = os.path.join(STATIC_DIR, "uploads", "exemplar", file_key)
    os.makedirs(out_dir, exist_ok=True)
    pdf = pdfium.PdfDocument(pdf_bytes)
    paths = []
    try:
        for i in range(len(pdf)):
            path = os.path.join(out_dir, f"page_{i + 1}.jpg")
            if not os.path.exists(path):
                pdf[i].render(scale=scale).to_pil().convert("RGB").save(path, "JPEG", quality=90)
            paths.append(path)
    finally:
        pdf.close()
    return paths


def crop_question_figures(items: List[Dict[str, Any]], page_paths: List[str]) -> None:
    """Crops figure_box regions with the existing cropper and stores figure_url on each question."""
    from backend.services.cropper import crop_figure_from_image
    for it in items:
        box = it.get("figure_box") or []
        if not it.get("has_figure") or len(box) != 4:
            continue
        try:
            page = int(it.get("page") or 0)
        except (TypeError, ValueError):
            page = 0
        if not 1 <= page <= len(page_paths):
            it["figure_error"] = f"figure page {it.get('page')} out of range"
            continue
        try:
            it["figure_url"] = crop_figure_from_image(page_paths[page - 1], [float(v) for v in box])
        except Exception as e:
            it["figure_error"] = str(e)


def extract_from_pdf(url: str, kind: str, api_key: Optional[str] = None, model_name: Optional[str] = None,
                     progress: ProgressFn = None) -> List[Dict[str, Any]]:
    """
    kind: 'questions' | 'answers'. Results (including cropped figure URLs) are cached on disk per file.
    Questions are read from rendered page images so figure boxes map to a concrete page image;
    answer keys are text-only and are sent as native PDF windows.
    """
    key = _file_key(url)
    cache_path = os.path.join(EXTRACTION_CACHE_DIR, f"{key}_{kind}_v2.json")
    if os.path.exists(cache_path):
        with open(cache_path, "r", encoding="utf-8") as f:
            return json.load(f)

    pdf_bytes = load_pdf_bytes(url)
    items: List[Dict[str, Any]] = []
    if kind == "questions":
        from google.genai import types
        page_paths = render_pdf_pages(pdf_bytes, key)
        windows = [(s, min(len(page_paths), s + EXEMPLAR_PAGES_PER_CALL)) for s in range(0, len(page_paths), EXEMPLAR_PAGES_PER_CALL)]
        for i, (s0, s1) in enumerate(windows, 1):
            start, end = s0 + 1, s1
            if progress:
                progress({"message": f"Reading question pages {start}-{end} ({i}/{len(windows)})..."})
            parts: List[Any] = []
            for n in range(start, end + 1):
                with open(page_paths[n - 1], "rb") as f:
                    parts += [f"Page {n}", types.Part.from_bytes(data=f.read(), mime_type="image/jpeg")]
            for entry in _gemini_json(parts, QUESTION_PROMPT.format(start=start, end=end), QUESTION_SCHEMA,
                                      api_key, "Exemplar Questions Extraction", model_name):
                entry.setdefault("page", start)
                entry["_window"] = i
                items.append(entry)
        if progress:
            progress({"message": "Cropping figures..."})
        crop_question_figures(items, page_paths)
    else:
        parts_list = split_pdf(pdf_bytes)
        for i, (start, end, part) in enumerate(parts_list, 1):
            if progress:
                progress({"message": f"Reading answer pages {start}-{end} ({i}/{len(parts_list)})..."})
            for entry in _gemini_json(part, ANSWER_PROMPT.format(start=start, end=end), ANSWER_SCHEMA,
                                      api_key, "Exemplar Answers Extraction", model_name):
                entry.setdefault("page", start)
                entry["_window"] = i
                items.append(entry)

    os.makedirs(EXTRACTION_CACHE_DIR, exist_ok=True)
    with open(cache_path, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False)
    return items


# ---------------------------------------------------------------------------
# Numbering, chapter membership and merge (pure functions, unit tested)
# ---------------------------------------------------------------------------

def chapter_prefix(numbers: List[str]) -> Optional[str]:
    """Majority 'X' in 'X.Y' question numbers, e.g. '3' for 3.1, 3.2 ..."""
    counts: Dict[str, int] = {}
    for n in numbers:
        m = re.match(r"^\s*(\d{1,2})\.(\d{1,3})\s*$", str(n))
        if m:
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    if not counts:
        return None
    best = max(counts, key=counts.get)
    return best if counts[best] >= max(2, len(numbers) // 3) else None


def number_key(number: Any, prefix: Optional[str]) -> str:
    """'3.12' -> '12' when prefix is '3'; '12.' -> '12'; keeps sub-part letters out."""
    s = str(number or "").strip().rstrip(".")
    if prefix and re.match(rf"^{re.escape(prefix)}\.\d", s):
        s = s[len(prefix) + 1:]
    m = re.match(r"^(\d+)", s)
    return m.group(1) if m else s


def number_prefix(number: Any) -> Optional[str]:
    m = re.match(r"^\s*(\d{1,2})\.(\d{1,3})\s*\.?$", str(number or ""))
    return m.group(1) if m else None


def heading_matches(heading: str, chapter_number: Optional[str], chapter_name: str) -> Optional[bool]:
    """True/False when the heading clearly is/isn't this chapter; None for UNKNOWN.
    The chapter title is trusted over the number (numbering differs between NCERT editions)."""
    h = str(heading or "").strip()
    if not h or h.upper() == "UNKNOWN":
        return None
    title = h.lower()
    name_words = [w for w in re.findall(r"[a-z]+", (chapter_name or "").lower()) if len(w) > 2]
    if name_words and all(re.search(rf"\b{w}", title) for w in name_words):
        return True
    m = re.search(r"chapter\s*[-:]?\s*(\d{1,2})", h, re.IGNORECASE) or re.match(r"^\s*(\d{1,2})\b", h)
    if m and chapter_number:
        has_other_title = len(re.findall(r"[a-z]{3,}", re.sub(r"chapter", "", title))) >= 2
        return m.group(1) == str(chapter_number) and not has_other_title
    return False


def select_chapter_answers(
    answer_files: List[Tuple[str, List[Dict[str, Any]]]],
    chapter_number: Optional[str],
    chapter_name: str,
    prefix: Optional[str],
) -> Dict[str, Dict[str, Any]]:
    """
    ``answer_files`` is an ordered list of (role, entries) with role in
    {'previous', 'own', 'next'} in book order. Entries printed before the first
    heading of a file inherit the last heading of the file before it, which is
    how answers that continue across files are attributed correctly.
    Returns {number_key: entry}; entries from the chapter's own file win.
    """
    selected: Dict[str, Dict[str, Any]] = {}
    carry: Optional[bool] = None  # does the heading in force at the end of the previous file match us?
    priority = {"own": 0, "next": 1, "previous": 2}
    for role, entries in answer_files:
        state = carry
        file_has_heading = any(heading_matches(e.get("chapter_heading"), chapter_number, chapter_name) is not None for e in entries)
        for e in entries:
            m = heading_matches(e.get("chapter_heading"), chapter_number, chapter_name)
            if m is not None:
                state = m
            num_prefix = number_prefix(e.get("number"))
            if prefix and num_prefix:
                belongs = num_prefix == prefix
            elif state is None:
                # Before any heading: continuation of the previous file's last chapter. With no
                # information at all, only the chapter's own heading-less file is trusted.
                belongs = role == "own" and not file_has_heading
            else:
                belongs = state
            if not belongs:
                continue
            key = number_key(e.get("number"), prefix)
            existing = selected.get(key)
            if existing is None or priority[role] < priority[existing["_role"]]:
                selected[key] = {**e, "_role": role}
        # A heading-less own file is entirely ours, so the next file's leading entries continue it.
        carry = True if (state is None and role == "own" and not file_has_heading) else state
    return selected


def parse_option_letters(answer: str) -> List[str]:
    a = str(answer or "")
    letters = re.findall(r"\(\s*([a-hA-H])\s*\)", a)
    if not letters and re.fullmatch(r"\s*[a-hA-H](\s*(?:,|&|and)\s*(?:and\s+)?[a-hA-H])*\s*\.?\s*", a, re.IGNORECASE):
        letters = re.findall(r"\b([a-hA-H])\b", a)
    return list(dict.fromkeys(l.upper() for l in letters))


def build_staged_question(raw: Dict[str, Any], answer: Optional[Dict[str, Any]], chapter: Dict[str, Any],
                          sources: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Maps one extracted question (+ its official answer) onto the staging schema."""
    kind = str(raw.get("kind") or "").lower()
    options = [str(o).strip() for o in raw.get("options") or [] if str(o).strip()]
    ans_text = str((answer or {}).get("answer") or "").strip()
    solution = str((answer or {}).get("solution") or "").strip()
    letters = parse_option_letters(ans_text)
    notes: List[str] = []

    if options and kind in ("single", "multiple", "mcq"):
        valid = [l for l in letters if LETTERS.index(l) < len(options)]
        q_type = "mcq_multi" if (kind == "multiple" or len(valid) > 1) else "mcq"
        chosen = [options[LETTERS.index(l)] for l in valid]
        if q_type == "mcq":
            question_data = {"options": options, "correct_answer": chosen[0] if chosen else ""}
        else:
            question_data = {"options": options, "correct_answers": chosen, "correct_answer": ", ".join(chosen)}
        answer_key = ",".join(valid)
        if answer and not valid:
            notes.append(f"Official answer '{ans_text}' could not be mapped to an option.")
        section_label, section_index = "Section B", 1
    else:
        q_type = "theory"
        model_answer = solution or ans_text
        question_data = {"correct_answer": model_answer}
        answer_key = ans_text
        section_label, section_index = "Section A", 0

    if not answer:
        notes.append("Official answer not found in the exemplar answer key.")
    if raw.get("has_figure") and not raw.get("figure_url"):
        reason = f" ({raw['figure_error']})" if raw.get("figure_error") else ""
        notes.append(f"Figure required: {raw.get('figure_description') or 'attach the figure'} (page {raw.get('page')}){reason}.")

    return {
        "question_number": str(raw.get("number") or ""),
        "question_text": str(raw.get("text") or "").strip(),
        "question_type": q_type,
        "section_label": section_label,
        "section_index": section_index,
        "question_data": question_data,
        "options": [{"label": LETTERS[i], "text": t} for i, t in enumerate(options[:len(LETTERS)])] if q_type != "theory" else [],
        "correct_answer": answer_key,
        "answer_key": answer_key,
        "explanation": {"summary": solution, "definition": "", "steps": [], "common_mistake": ""},
        "required_keywords": [],
        "subtopic_id": None,
        "secondary_subtopic_ids": [],
        "chapter_id": chapter.get("id"),
        "difficulty_level": 3,
        "subject": chapter.get("name") or "",
        "is_ai_generated": False,
        "source_kind": "ncert_exemplar",
        "exemplar_section": raw.get("section") or "",
        "official_answer": ans_text,
        "official_solution": solution,
        "has_figure": bool(raw.get("has_figure")),
        "figure_url": raw.get("figure_url"),
        "media_url": raw.get("figure_url"),
        "figure_box": raw.get("figure_box") or None,
        "figure_description": raw.get("figure_description") or "",
        "page_number": str(raw.get("page") or ""),
        "import_notes": notes,
        "sources": sources,
    }


def dedupe_questions(items: List[Dict[str, Any]], prefix: Optional[str]) -> List[Dict[str, Any]]:
    """Keeps one entry per question number (the longest text wins), in first-seen order."""
    by_key: Dict[str, Dict[str, Any]] = {}
    order: List[str] = []
    for it in items:
        key = number_key(it.get("number"), prefix)
        if not key:
            continue
        if key not in by_key:
            order.append(key)
            by_key[key] = it
        elif len(str(it.get("text") or "")) > len(str(by_key[key].get("text") or "")):
            by_key[key] = it
    return [by_key[k] for k in order]


# ---------------------------------------------------------------------------
# Enrichment (explanations + subtopic + difficulty + keywords)
# ---------------------------------------------------------------------------

def _enrich_prompt(batch: List[Dict[str, Any]], catalog: List[Dict[str, Any]], chapter_name: str) -> str:
    lines = []
    for i, q in enumerate(batch, 1):
        inner = q["question_data"]
        opts = " | ".join(f"{LETTERS[j]}) {o}" for j, o in enumerate(inner.get("options") or []))
        lines.append(
            f"E{i} [{q['question_type']}] {q['question_text'][:700]}"
            + (f"\nOptions: {opts}" if opts else "")
            + f"\nOfficial answer: {q['official_answer'] or '(missing)'}"
            + (f"\nOfficial solution: {q['official_solution'][:700]}" if q["official_solution"] else "")
        )
    subtopics = format_catalog_for_prompt(catalog) if catalog else "(no taxonomy: use \"\")"
    return f"""Chapter: {chapter_name}. These are official NCERT Exemplar questions with their OFFICIAL answers.
For each, write a rigorous student-facing explanation that arrives at the official answer (never change it;
if you are confident it is wrong, still explain it but set "dispute" to a one-line reason).

SUBTOPICS:
{subtopics}

QUESTIONS:
{chr(10).join(lines)}

Return ONLY a JSON array, one object per question in order:
{{"id":"E1","s":"S3","also":[],"difficulty":1-5 (1 recall .. 3 NEET .. 4 JEE Main .. 5 JEE Advanced),
"keywords":["snake_case_concept", ...2-5],
"explanation":{{"summary":"...","definition":"key law/definition","steps":[{{"title":"...","text":"... LaTeX in $...$"}}],"common_mistake":"..."}},
"dispute":""}}"""


def enrich_questions(questions: List[Dict[str, Any]], catalog: List[Dict[str, Any]], chapter_name: str,
                     model_name: Optional[str] = None, api_key: Optional[str] = None,
                     progress: ProgressFn = None) -> None:
    """In-place enrichment. Falls back to lexical subtopic matching when the LLM is unavailable."""
    import json_repair
    from backend.services.llm_generation_service import (
        get_meta_client, DEFAULT_GENERATION_MODEL, FALLBACK_GENERATION_MODEL, clean_json_text,
    )
    from backend.services.token_logger import log_token_usage

    client = None
    try:
        client = get_meta_client(api_key)
    except Exception as e:
        print(f"[Exemplar] Meta client unavailable, skipping LLM enrichment: {e}")

    model = model_name or DEFAULT_GENERATION_MODEL
    total_batches = (len(questions) + ENRICH_BATCH_SIZE - 1) // ENRICH_BATCH_SIZE
    for b, start in enumerate(range(0, len(questions), ENRICH_BATCH_SIZE), 1):
        batch = questions[start:start + ENRICH_BATCH_SIZE]
        results: List[Any] = []
        if client:
            if progress:
                progress({"message": f"Writing explanations & linking subtopics ({b}/{total_batches})..."})
            messages = [
                {"role": "system", "content": "You are a senior NEET/JEE physics, chemistry, biology and maths faculty member. Output strict JSON only."},
                {"role": "user", "content": _enrich_prompt(batch, catalog, chapter_name)},
            ]
            try:
                try:
                    resp = client.chat.completions.create(model=model, messages=messages, temperature=0.2)
                    used = model
                except Exception:
                    resp = client.chat.completions.create(model=FALLBACK_GENERATION_MODEL, messages=messages, temperature=0.2)
                    used = FALLBACK_GENERATION_MODEL
                log_token_usage(action=f"Exemplar Enrichment ({chapter_name})", model_name=used,
                                items_count=len(batch), response_obj=resp)
                parsed = json_repair.repair_json(clean_json_text(resp.choices[0].message.content or ""), return_objects=True)
                results = parsed if isinstance(parsed, list) else []
            except Exception as e:
                print(f"[Exemplar] Enrichment batch {b} failed: {e}")

        by_idx: Dict[int, Dict[str, Any]] = {}
        for pos, item in enumerate(results):
            if isinstance(item, dict):
                m = re.search(r"(\d+)", str(item.get("id") or ""))
                idx = int(m.group(1)) - 1 if m else pos
                if 0 <= idx < len(batch):
                    by_idx.setdefault(idx, item)

        for idx, q in enumerate(batch):
            item = by_idx.get(idx) or {}
            expl = item.get("explanation")
            if isinstance(expl, dict) and (expl.get("summary") or expl.get("steps")):
                steps = [
                    {"step_number": n, "title": str(s.get("title") or f"Step {n}"), "text": str(s.get("text") or "")}
                    if isinstance(s, dict) else {"step_number": n, "title": f"Step {n}", "text": str(s)}
                    for n, s in enumerate(expl.get("steps") or [], 1)
                ]
                q["explanation"] = {
                    "summary": str(expl.get("summary") or q["official_solution"]),
                    "definition": str(expl.get("definition") or ""),
                    "steps": steps,
                    "common_mistake": str(expl.get("common_mistake") or ""),
                }
            try:
                q["difficulty_level"] = max(1, min(5, int(item.get("difficulty") or 3)))
            except (TypeError, ValueError):
                pass
            kws = item.get("keywords")
            if isinstance(kws, list):
                q["required_keywords"] = [str(k) for k in kws][:6]
            if item.get("dispute"):
                q["import_notes"].append(f"Explainer disputes the official answer: {item['dispute']}")

            sid = resolve_subtopic_id(item.get("s"), catalog) if catalog else None
            method = "llm_tag" if sid else None
            if catalog and not sid:
                sid = lexical_classify(question_text_for_matching(q), catalog)
                method = "lexical" if sid else None
            q["subtopic_id"] = sid
            q["subtopic_link"] = method
            q["secondary_subtopic_ids"] = [
                x for x in dedupe_ids(resolve_subtopic_id(a, catalog) for a in item.get("also") or []) if x != sid
            ] if catalog else []


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def _neighbour_chapters(chapter: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    if not chapter.get("subject_id"):
        return None, None
    chapters = get_subject_chapters(chapter["subject_id"])
    ids = [c["id"] for c in chapters]
    if chapter["id"] not in ids:
        return None, None
    i = ids.index(chapter["id"])
    prev_c = chapters[i - 1] if i > 0 else None
    next_c = chapters[i + 1] if i + 1 < len(chapters) else None
    return prev_c, next_c


def import_chapter_exemplar(
    chapter_id: str,
    replace_existing: bool = False,
    enrich: bool = True,
    convert_subjective: bool = True,
    gemini_model: Optional[str] = None,
    gemini_api_key: Optional[str] = None,
    meta_model: Optional[str] = None,
    meta_api_key: Optional[str] = None,
    progress: ProgressFn = None,
) -> Dict[str, Any]:
    from backend.services.supabase_service import get_supabase_client, save_staged_question

    def report(msg: str, pct: Optional[int] = None):
        print(f"[Exemplar] {msg}")
        if progress:
            progress({"message": msg, **({"progress": pct} if pct is not None else {})})

    chapter = get_chapter_record(chapter_id)
    if not chapter:
        raise ValueError("Chapter not found.")
    q_url = (chapter.get("exemplar_questions") or "").strip()
    a_url = (chapter.get("exemplar_answers") or "").strip()
    if not q_url:
        raise ValueError(f"Chapter '{chapter.get('name')}' has no exemplar_questions link.")

    session_id = exemplar_session_id(chapter_id)
    client_sb = get_supabase_client()
    existing = client_sb.table("staged_questions").select("id, question_number").eq("session_id", session_id).execute().data or []
    if existing and replace_existing:
        client_sb.table("staged_questions").delete().eq("session_id", session_id).execute()
        existing = []

    report("Extracting questions from the exemplar PDF...", 5)
    raw_questions = extract_from_pdf(q_url, "questions", gemini_api_key, gemini_model,
                                     progress=lambda p: report(p["message"]))
    prefix = chapter_prefix([q.get("number") for q in raw_questions])
    raw_questions = dedupe_questions(raw_questions, prefix)
    chapter_number = prefix or (str(chapter.get("sequence_order")) if chapter.get("sequence_order") else None)
    report(f"Found {len(raw_questions)} questions (chapter number {chapter_number or 'unknown'}).", 35)

    # --- Answers: own file first, then neighbours only if answers are still missing ---
    wanted = {number_key(q.get("number"), prefix) for q in raw_questions}
    answer_files: Dict[str, Tuple[str, List[Dict[str, Any]]]] = {}
    answers: Dict[str, Dict[str, Any]] = {}
    answer_urls_used: List[str] = []

    def load_answers(role: str, url: str):
        if url and role not in answer_files:
            report(f"Reading {role} chapter answer key...")
            answer_files[role] = (role, extract_from_pdf(url, "answers", gemini_api_key, gemini_model,
                                                         progress=lambda p: report(p["message"])))
            answer_urls_used.append(url)

    def recompute():
        ordered = [answer_files[r] for r in ("previous", "own", "next") if r in answer_files]
        return select_chapter_answers(ordered, chapter_number, chapter.get("name") or "", prefix)

    if a_url:
        load_answers("own", a_url)
        answers = recompute()
    prev_c, next_c = _neighbour_chapters(chapter)
    for role, neighbour in (("next", next_c), ("previous", prev_c)):
        if wanted - set(answers) and neighbour:
            n_url = (neighbour.get("exemplar_answers") or "").strip()
            if n_url and n_url != a_url:
                load_answers(role, n_url)
                answers = recompute()
    matched = len(wanted & set(answers))
    report(f"Matched official answers for {matched}/{len(wanted)} questions.", 60)

    sources = [{"type": "open_source_qa", "title": f"NCERT Exemplar - {chapter.get('name')}", "url": q_url}]
    sources += [{"type": "open_source_qa", "title": "NCERT Exemplar Answers", "url": u} for u in answer_urls_used]

    staged_numbers = {number_key(r.get("question_number"), prefix) for r in existing}
    # Promoted questions are deleted from staging; skip them too (provenance kept in production).
    try:
        promoted = client_sb.table("questions").select("verification_data").eq("batch", session_id).execute().data or []
        staged_numbers |= {number_key((p.get("verification_data") or {}).get("source_question_number"), prefix)
                           for p in promoted if (p.get("verification_data") or {}).get("source_question_number")}
    except Exception as e:
        print(f"[Exemplar] Could not read promoted exemplar questions (duplicates possible): {e}")
    questions = []
    for raw in raw_questions:
        key = number_key(raw.get("number"), prefix)
        if key in staged_numbers:
            continue
        questions.append(build_staged_question(raw, answers.get(key), chapter, sources))
    skipped_existing = len(raw_questions) - len(questions)

    catalog = load_chapter_catalog(chapter_id)

    # --- Fit every item into the app's 4 types (mcq / theory / tof / mtf) ---
    from backend.services.exemplar_conversion import convert_multi_correct, convert_subjective_questions
    questions = [convert_multi_correct(q) if q["question_type"] == "mcq_multi" else q for q in questions]
    subjective_idx = [i for i, q in enumerate(questions) if q["question_type"] == "theory"]
    converted: Dict[int, List[Dict[str, Any]]] = {}
    if convert_subjective and subjective_idx:
        try:
            sub_results = convert_subjective_questions(
                [questions[i] for i in subjective_idx], catalog, chapter.get("name") or "",
                meta_model, meta_api_key, progress=lambda p: report(p["message"]))
            converted = {subjective_idx[k]: v for k, v in sub_results.items()}
        except Exception as e:
            print(f"[Exemplar] Subjective conversion unavailable: {e}")
    for i in subjective_idx:
        if i not in converted:
            questions[i]["import_notes"].append(
                "Not converted: this subjective exemplar item could not be turned into an mcq/theory/tof/mtf item "
                "(numericals and long answers cannot be answered as spoken theory). Edit it or re-run the import.")

    direct = [q for i, q in enumerate(questions) if i not in converted]
    if enrich and direct:
        enrich_questions(direct, catalog, chapter.get("name") or "", meta_model, meta_api_key,
                         progress=lambda p: report(p["message"]))
    elif catalog:
        for q in direct:
            q["subtopic_id"] = lexical_classify(question_text_for_matching(q), catalog)
            q["subtopic_link"] = "lexical" if q["subtopic_id"] else None

    expanded: List[Dict[str, Any]] = []
    for i, q in enumerate(questions):
        expanded.extend(converted.get(i, [q]))
    converted_count = sum(len(v) for v in converted.values())
    questions = expanded

    report("Staging questions...", 90)
    from backend.services.question_quality import prepare_for_verification
    from datetime import datetime
    staged, parked, auto_verified, queued = 0, 0, 0, 0
    for i, q in enumerate(questions):
        # Extracted content + official key: no Gemini verification. Free local checks only.
        repaired, _changes, issues = prepare_for_verification(q)
        q = questions[i] = {**q, **repaired}
        blocking = [n for n in q["import_notes"] if n.startswith(
            ("Official answer not found", "Figure required", "Official answer '", "Explainer disputes", "Not converted"))]
        blocking += [f"[LOCAL_CHECK] {x}" for x in issues]
        needs_gemini = bool(q.get("needs_verification")) and not blocking
        passed = not blocking and not needs_gemini
        if blocking:
            remarks = " ".join(blocking)
        elif needs_gemini:
            remarks = (f"Converted from exemplar {q.get('original_format') or 'subjective'} Q{q.get('derived_from')} "
                       "(new wording/distractors): queued for compact Gemini verification.")
        else:
            remarks = "Official NCERT Exemplar question and answer key; Gemini verification not required."
        vdata = {
            "status": "passed" if passed else ("pending" if needs_gemini else "needs_review"),
            "remarks": remarks,
            "regeneration_attempts": 0,
            "needs_human_review": bool(blocking),
            "history": [{"timestamp": datetime.utcnow().isoformat(),
                         "status": "passed" if passed else ("queued" if needs_gemini else "parked"),
                         "source": "official_exemplar_key", "remarks": remarks}],
        }
        verified = True if passed else None
        q["verified"] = verified
        q["verification_data"] = vdata
        q["session_id"] = session_id
        save_staged_question(session_id=session_id, question_data=q, question_number=q["question_number"],
                             page_number=q["page_number"], verified=verified, verification_data=vdata, sources=sources)
        staged += 1
        parked += int(bool(blocking))
        auto_verified += int(passed)
        queued += int(needs_gemini)

    linked = sum(1 for q in questions if q.get("subtopic_id"))
    summary = {
        "status": "success",
        "chapter_id": chapter_id,
        "chapter_name": chapter.get("name"),
        "session_id": session_id,
        "questions_found": len(raw_questions),
        "already_staged_skipped": skipped_existing,
        "staged_count": staged,
        "answers_matched": matched,
        "answers_missing": sorted(wanted - set(answers), key=lambda x: int(x) if x.isdigit() else 0),
        "answer_files_used": [r for r in ("previous", "own", "next") if r in answer_files],
        "parked_for_review": parked,
        "auto_verified": auto_verified,
        "converted_items": converted_count,
        "queued_for_verification": queued,
        "figures_cropped": sum(1 for q in questions if q.get("figure_url")),
        "subtopics_linked": linked,
        "message": f"Staged {staged} exemplar question(s): {matched}/{len(wanted)} with official answers, "
                   f"{linked} linked to subtopics, {sum(1 for q in questions if q.get('figure_url'))} figures cropped, "
                   f"{converted_count} items created from numericals/long answers ({queued} queued for verification), "
                   f"{auto_verified} ready to promote, {parked} parked for human review.",
    }
    report(summary["message"], 100)
    return summary
