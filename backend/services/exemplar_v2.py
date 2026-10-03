"""
NCERT Exemplar import, v2: Muse reads the page images; every answer is grounded in the current textbook.

For a chapter row (``chapters.exemplar_questions`` / ``chapters.exemplar_answers``):

1. Questions   -> the question PDF's pages are rendered to images and Muse transcribes every question (no PDF
                  text layer, no OCR, no Gemini).
2. Model answers -> the answers PDF is NCERT's book-wide "Model Answers to Descriptive Questions": a random
                  selection of descriptive questions from all units, numbered on its own, never MCQs. Muse reads it
                  once per file (cached) and entries are matched to this chapter's questions by question TEXT.
3. Answer      -> Muse answers each question from the chapter's textbook text (and the model answer when NCERT
                  printed one), quotes the textbook sentence it relied on, picks the subtopic and says whether the
                  question is in the current NCERT at all. The quote is checked against the textbook by code.
4. Check       -> an independent blind solve (MCQs) or a review of the answer (descriptive questions without a model
                  answer); any disagreement parks the question for human review instead of staging it as verified.
5. Convert + stage -> the v1 conversion (subjective -> mcq/theory/tof/mtf) and staging, unchanged.

Questions on topics dropped from the current NCERT are kept (answered from standard NCERT biology) and marked
``out_of_current_ncert``; they stay out of the study notes.

CLI:  python -m backend.services.exemplar_v2 read <chapter_id>     steps 1-4 -> backend/data/exemplar_review/<id>.json
      (review: written answers without an NCERT model answer get `reviewed: true` only after a person checks them)
      python -m backend.services.exemplar_v2 stage <chapter_id>    step 5 from the review file, no model calls
      python -m backend.services.exemplar_v2 promote <chapter_id>  verified staged rows -> questions (batch 'exemplar')
      --session <id> stages/promotes under another session (tests).
"""

import base64
import hashlib
import io
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Tuple

from backend.services.chapter_sources import DATA_DIR, get_chapter_record, load_pdf_bytes, exemplar_session_id
from backend.services.exemplar_service import LETTERS, build_staged_question, canonical_section, same_source

MODEL_TASK = "exemplar_text"
RENDER_SCALE = float(os.getenv("EXEMPLAR_V2_SCALE", "1.5"))
QUESTION_PAGES_PER_CALL = 5
ANSWER_BATCH = 6
WORKERS = 4
CACHE_DIR = os.path.join(DATA_DIR, "exemplar_cache")
REVIEW_DIR = os.path.join(DATA_DIR, "exemplar_review")   # one reviewable JSON per chapter
PRICE = (0.10, 0.20)   # Muse, USD per M tokens in/out
USAGE = {"in": 0, "out": 0, "calls": 0}


# ---------------------------------------------------------------------------
# Muse
# ---------------------------------------------------------------------------

def _muse(content: Any, action: str, effort: str = "low") -> Any:
    """One Muse call; returns the parsed JSON (list or dict)."""
    import json_repair
    from backend.services.llm_providers import get_chat_client
    from backend.services.llm_generation_service import clean_json_text
    from backend.services.model_registry import get_task_model
    from backend.services.token_logger import log_token_usage

    model = get_task_model(MODEL_TASK)
    client = get_chat_client("meta")
    last = None
    for _ in range(3):
        try:
            resp = client.chat.completions.create(model=model, temperature=0, reasoning_effort=effort,
                                                  messages=[{"role": "user", "content": content}])
            log_token_usage(action=action, model_name=model, items_count=1, response_obj=resp)
            USAGE["in"] += resp.usage.prompt_tokens
            USAGE["out"] += resp.usage.completion_tokens
            USAGE["calls"] += 1
            return json_repair.repair_json(clean_json_text(resp.choices[0].message.content or ""), return_objects=True)
        except Exception as e:   # transient API errors
            last = e
    raise RuntimeError(f"{action} failed: {last}")


def _pages(pdf_bytes: bytes) -> List[str]:
    """Every page as a base64 JPEG data URL."""
    import pypdfium2 as pdfium
    pdf = pdfium.PdfDocument(pdf_bytes)
    out = []
    try:
        for i in range(len(pdf)):
            buf = io.BytesIO()
            pdf[i].render(scale=RENDER_SCALE).to_pil().convert("RGB").save(buf, "JPEG", quality=85)
            out.append("data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode())
    finally:
        pdf.close()
    return out


def _images(urls: List[str]) -> List[Dict[str, Any]]:
    return [{"type": "image_url", "image_url": {"url": u}} for u in urls]


# ---------------------------------------------------------------------------
# 1. Questions
# ---------------------------------------------------------------------------

QUESTIONS_PROMPT = """These are pages {start}-{end} of an NCERT Exemplar chapter.{context}
Transcribe EVERY question that starts on these pages, exactly as printed, as a JSON array in order:
{{"section": the heading it sits under (e.g. "Multiple Choice Questions", "Very Short Answer Type Questions"),
  "number": the printed number ("12"),
  "kind": "single" (MCQ, one correct option), "multiple" (MCQ, one or more correct) or "subjective",
  "text": the full question without its options. Keep sub-parts as "a. ... b. ...". For a match-the-following
          question write both columns into the text: "Column I: A. Family, B. Kingdom ... Column II: i. tuberosum, ...",
  "options": the option texts in order WITHOUT their labels ([] for subjective questions); when an option points at
             other options ("Both a & b"), copy it as printed,
  "has_figure": true only if a figure, diagram or graph is printed with the question,
  "figure_description": what the figure shows, with its labels (else ""),
  "page": the page number (from {start} to {end}) the question starts on}}
Rules: copy the wording exactly; scientific names in *asterisks* (italic); chemical formulas and maths in $...$ (e.g.
$CO_2$); nothing else in $...$. If a question's options continue on the next page, include them. Skip headings, page
headers, footers and watermarks. Return ONLY the JSON array."""


def read_questions(pages: List[str]) -> List[Dict[str, Any]]:
    windows = [(s, min(s + QUESTION_PAGES_PER_CALL, len(pages))) for s in range(0, len(pages), QUESTION_PAGES_PER_CALL)]

    def one(w):
        s, e = w
        ctx = ""
        imgs = pages[s:e]
        if e < len(pages):
            ctx = f" The last image is page {e + 1}, given ONLY to finish a question that runs over the page break."
            imgs = imgs + [pages[e]]
        got = _muse([{"type": "text", "text": QUESTIONS_PROMPT.format(start=s + 1, end=e, context=ctx)}] + _images(imgs),
                    "Exemplar v2 questions")
        return [q for q in (got if isinstance(got, list) else []) if isinstance(q, dict)]

    with ThreadPoolExecutor(WORKERS) as ex:
        found = [q for batch in ex.map(one, windows) for q in batch]
    out, seen = [], set()
    for q in found:
        q["number"] = f"{canonical_section(q.get('section'))} {re.sub(r'[^0-9.]', '', str(q.get('number')))}"
        if q["number"] not in seen:
            seen.add(q["number"])
            out.append(q)
    return out


# ---------------------------------------------------------------------------
# 2. NCERT model answers (one book-wide file, read once)
# ---------------------------------------------------------------------------

ANSWER_BOOK_PROMPT = """This is page {page} of NCERT's "Model Answers to Descriptive Questions" (answers to selected
questions from all chapters).{context} Transcribe every question-answer entry that STARTS on page {page}, as a JSON array:
{{"section": "VSA" | "SA" | "LA", "number": the printed number, "question": the full question text,
  "answer": the full printed answer (keep its list items and sub-parts), "has_figure": true if the entry prints a figure}}
Scientific names in *asterisks*; formulas in $...$. Return ONLY the JSON array ([] if no entry starts on this page)."""


def read_answer_book(url: str) -> List[Dict[str, Any]]:
    os.makedirs(CACHE_DIR, exist_ok=True)
    path = os.path.join(CACHE_DIR, f"{hashlib.md5(url.split('/view')[0].encode()).hexdigest()[:16]}_answerbook_v2.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    pages = _pages(load_pdf_bytes(url))

    def one(i):
        imgs = pages[i:i + 2]
        ctx = " The second image is the next page, given ONLY to finish an answer that runs over." if len(imgs) > 1 else ""
        got = _muse([{"type": "text", "text": ANSWER_BOOK_PROMPT.format(page=i + 1, context=ctx)}] + _images(imgs),
                    "Exemplar v2 answer book")
        return [{**e, "page": i + 1} for e in (got if isinstance(got, list) else []) if isinstance(e, dict)]

    with ThreadPoolExecutor(WORKERS) as ex:
        book = [e for batch in ex.map(one, range(len(pages))) for e in batch]
    json.dump(book, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return book


def _norm(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", str(s or "").lower().replace("*", "")).split())


def match_model_answers(questions: List[Dict[str, Any]], book: List[Dict[str, Any]]) -> int:
    """Attaches NCERT's model answer to each question whose text it answers (by text, never by number)."""
    n = 0
    for q in questions:
        if q.get("kind") != "subjective":
            continue
        qt = _norm(q.get("text"))
        best, score = None, 0.0
        for e in book:
            r = SequenceMatcher(None, qt, _norm(e.get("question"))).ratio()
            if r > score:
                best, score = e, r
        if best and score >= 0.85:
            q["model_answer"], q["model_answer_page"] = best.get("answer") or "", best.get("page")
            n += 1
    return n


# ---------------------------------------------------------------------------
# 3. Answer from the textbook; 4. independent check
# ---------------------------------------------------------------------------

def chapter_textbook(chapter_id: str, catalog: List[Dict[str, Any]]) -> str:
    from backend.services.supabase_service import get_supabase_client
    keys = {c["id"]: c["key"] for c in catalog}
    rows = get_supabase_client().table("textbook_chunks").select("chunk_text, subtopic_id, section_number, page_start") \
        .eq("chapter_id", chapter_id).execute().data or []
    rows.sort(key=lambda r: ([int(x) for x in re.findall(r"\d+", str(r.get("section_number") or ""))] or [999],
                             r.get("page_start") or 0))
    return "\n\n".join(f"[{keys.get(r.get('subtopic_id'), '-')}] {r['chunk_text'].strip()}" for r in rows)


ANSWER_PROMPT = """You are answering NCERT Exemplar questions for Class 11 students, grounded in the CURRENT NCERT textbook
chapter below. Each paragraph of the textbook starts with its subtopic key in brackets.

SUBTOPICS:
{subtopics}

TEXTBOOK:
{textbook}

QUESTIONS:
{questions}

For each question return:
{{"id": "Q1",
  "in_current_ncert": true if the textbook above teaches what the question asks, false if the topic is not in it,
  "evidence": the textbook sentence(s) your answer rests on, copied word for word (join several with " ... "); "" if not in it,
  "s": the key of the ONE subtopic the question tests (for a question on several categories at once, the general one),
  "answer": for an MCQ the letter(s) of the correct option ("c"); for a descriptive question a complete answer a topper
            would write, in exam wording, keeping every point of the NCERT model answer when one is given,
  "explanation": {{"summary": one line, "steps": [2-4 sentences that reason to the answer from the textbook's facts],
                   "common_mistake": the specific wrong answer students give, or ""}},
  "difficulty": 1-5 (1 recall, 3 NEET level), "keywords": [2-4 snake_case concepts]}}
Rules: answer from the textbook; where it is silent (topics dropped from the current NCERT), answer from standard NCERT
biology and set in_current_ncert false. An NCERT model answer is authoritative. Explanations name options by their
content, never by letter. Scientific names in *asterisks*; formulas in $...$; nothing else in $...$.
Return ONLY JSON: {{"items": [...]}}"""

CHECK_PROMPT = """Check these answers to NCERT Exemplar questions independently, using the textbook below (and standard NCERT
biology where the textbook is silent).

TEXTBOOK:
{textbook}

QUESTIONS:
{questions}

For an MCQ, solve it yourself and give the letter(s). For a descriptive question, judge the proposed answer.
Return ONLY JSON: {{"items": [{{"id": "Q1", "letters": "c" (MCQs only), "verdict": "correct" | "wrong" | "incomplete",
"issue": what is wrong or missing ("" if correct)}}]}}"""


def _q_block(i: int, q: Dict[str, Any], with_answer: bool = False) -> str:
    s = f"Q{i} [{q['number']}] {q.get('text')}"
    for k, o in enumerate(q.get("options") or []):
        s += f"\n  {'abcdefgh'[k]}. {o}"
    if q.get("model_answer"):
        s += f"\n  NCERT model answer: {q['model_answer']}"
    if with_answer and q.get("kind") == "subjective":
        s += f"\n  Proposed answer: {q.get('answer')}"
    return s


def _letters(v: Any) -> List[str]:
    return sorted(set(re.findall(r"[a-h]", str(v or "").lower())))


def answer_questions(questions: List[Dict[str, Any]], textbook: str, catalog: List[Dict[str, Any]]) -> None:
    from backend.services.taxonomy_resolver import format_catalog_for_prompt, resolve_subtopic_id
    batches = [questions[i:i + ANSWER_BATCH] for i in range(0, len(questions), ANSWER_BATCH)]
    subs = format_catalog_for_prompt(catalog)

    def one(batch):
        body = "\n\n".join(_q_block(i, q) + (f"\n  A reviewer disagreed with an earlier answer: {q['check'].get('issue')} "
                                             "Re-examine it against the textbook and answer again."
                                             if q.get("check") and not q["check"]["ok"] else "")
                           for i, q in enumerate(batch, 1))
        got = _muse([{"type": "text", "text": ANSWER_PROMPT.format(subtopics=subs, textbook=textbook, questions=body)}],
                    "Exemplar v2 answer", effort="medium")
        items = got.get("items") if isinstance(got, dict) else got
        by_id = {str(x.get("id")): x for x in items or [] if isinstance(x, dict)}
        for i, q in enumerate(batch, 1):
            a = by_id.get(f"Q{i}") or {}
            q["answer"] = a.get("answer") or ""
            q["in_current_ncert"] = bool(a.get("in_current_ncert"))
            q["evidence"] = a.get("evidence") or ""
            q["subtopic_id"] = resolve_subtopic_id(a.get("s"), catalog)
            q["explanation"] = a.get("explanation") if isinstance(a.get("explanation"), dict) else {}
            q["difficulty"], q["keywords"] = a.get("difficulty") or 3, a.get("keywords") or []

    def check(batch):
        body = "\n\n".join(_q_block(i, q, True) for i, q in enumerate(batch, 1))
        got = _muse([{"type": "text", "text": CHECK_PROMPT.format(textbook=textbook, questions=body)}],
                    "Exemplar v2 check", effort="medium")
        items = got.get("items") if isinstance(got, dict) else got
        by_id = {str(x.get("id")): x for x in items or [] if isinstance(x, dict)}
        for i, q in enumerate(batch, 1):
            c = by_id.get(f"Q{i}") or {}
            if q.get("kind") == "subjective":
                ok = str(c.get("verdict") or "").lower() == "correct" or bool(q.get("model_answer"))
            else:
                ok = _letters(c.get("letters")) == _letters(q.get("answer"))
            q["check"] = {"ok": ok, **{k: c.get(k) for k in ("letters", "verdict", "issue")}}

    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(one, batches))
        list(ex.map(check, batches))
        # one repair round: re-answer what the check disputed (with its reason), then check those again
        failed = [q for q in questions if not q["check"]["ok"]]
        redo = [failed[i:i + ANSWER_BATCH] for i in range(0, len(failed), ANSWER_BATCH)]
        list(ex.map(one, redo))
        list(ex.map(check, redo))


def evidence_found(evidence: str, textbook: str) -> bool:
    """Every quoted fragment must really be in the textbook (8+ consecutive words of it, at least)."""
    book = _norm(textbook)
    parts = [_norm(p) for p in re.split(r"\.\.\.|…", evidence or "") if len(_norm(p).split()) >= 4]
    if not parts:
        return False
    for p in parts:
        w = p.split()
        if p not in book and not any(" ".join(w[i:i + 8]) in book for i in range(max(1, len(w) - 7))):
            return False
    return True


# ---------------------------------------------------------------------------
# Clean-up rules the app needs
# ---------------------------------------------------------------------------

def clean_text(s: str) -> str:
    """Plain text for the app: no *italic* markers, $...$ only around real maths/chemistry."""
    s = re.sub(r"\*([^*]+)\*", r"\1", str(s or ""))
    return re.sub(r"\$([A-Za-z][A-Za-z .'-]*)\$", r"\1", s)   # $Brassica campestris$ -> Brassica campestris


def clean_options(options: List[str]) -> List[str]:
    """Options that point at other options break when the app shuffles them: spell them out."""
    opts = [re.sub(r"^[–−-]\s*", "-", clean_text(o).strip()) for o in options]   # "– Aceae" -> "-Aceae"
    out = []
    for o in opts:
        m = re.fullmatch(r"(?i)both\s+\(?([a-d])\)?\s*(?:&|and)\s*\(?([a-d])\)?\.?", o)
        if m:
            a, b = (opts["abcd".index(x.lower())] for x in m.groups())
            o = f"Both {a[:1].lower() + a[1:]} and {b[:1].lower() + b[1:]}"
        out.append(o)
    return out


# ---------------------------------------------------------------------------
# Orchestration
# ---------------------------------------------------------------------------

def review_path(chapter_id: str) -> str:
    return os.path.join(REVIEW_DIR, f"{chapter_id}.json")


def read_chapter(chapter_id: str) -> Dict[str, Any]:
    """Steps 1-4: writes the review file (questions, answers, checks, notes). Stages nothing."""
    from backend.services.taxonomy_resolver import load_chapter_catalog
    chapter = get_chapter_record(chapter_id)
    q_url = (chapter.get("exemplar_questions") or "").strip()
    a_url = (chapter.get("exemplar_answers") or "").strip()
    if not q_url:
        raise ValueError(f"{chapter.get('name')}: no exemplar_questions link")
    catalog = load_chapter_catalog(chapter_id)
    textbook = chapter_textbook(chapter_id, catalog)

    print("[Exemplar v2] reading question pages...")
    questions = read_questions(_pages(load_pdf_bytes(q_url)))
    print(f"[Exemplar v2] {len(questions)} questions")
    matched = 0
    if a_url and not same_source(q_url, a_url):
        print("[Exemplar v2] reading the NCERT model answers (cached after the first chapter)...")
        matched = match_model_answers(questions, read_answer_book(a_url))
    print(f"[Exemplar v2] NCERT model answers matched: {matched}")
    answer_questions(questions, textbook, catalog)

    for q in questions:
        q["text"], q["options"] = clean_text(q.get("text")), clean_options(q.get("options") or [])
        notes = []
        if q["in_current_ncert"] and not evidence_found(q.get("evidence"), textbook):
            notes.append("Check: the textbook quote behind the answer was not found in the chapter text.")
        if not q["check"]["ok"]:
            notes.append(f"Check: independent answer disagrees ({q['check'].get('letters') or q['check'].get('verdict')}: "
                         f"{q['check'].get('issue') or ''}).")
        if q.get("has_figure"):
            notes.append(f"Figure required: {q.get('figure_description')} (page {q.get('page')}): reuse a bank figure or draw one.")
        q["notes"] = notes

    report = {"chapter": chapter.get("name"), "questions": len(questions), "model_answers": matched,
              "in_current_ncert": sum(q["in_current_ncert"] for q in questions),
              "flagged": sum(bool(q["notes"]) for q in questions),
              "usage": {**USAGE, "usd": round(USAGE["in"] * PRICE[0] / 1e6 + USAGE["out"] * PRICE[1] / 1e6, 4)}}
    for q in questions:
        # a written answer with no NCERT model answer is the model's own: a person reviews it before it can pass
        q["reviewed"] = not (q["kind"] == "subjective" and not q.get("model_answer"))
    os.makedirs(REVIEW_DIR, exist_ok=True)
    json.dump({"report": report, "questions": questions}, open(review_path(chapter_id), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    report["review_file"] = review_path(chapter_id)
    report["to_review"] = sum(not q["reviewed"] for q in questions)
    return report


def stage_chapter(chapter_id: str, session_id: Optional[str] = None) -> Dict[str, Any]:
    """Step 5, from the (reviewed) review file: no model reads or answers again. A reviewer edits `answer` /
    `explanation`, sets `reviewed: true`, clears `notes` it has resolved and adds `media_url` for figures."""
    from backend.services.taxonomy_resolver import load_chapter_catalog
    chapter = get_chapter_record(chapter_id)
    data = json.load(open(review_path(chapter_id), encoding="utf-8"))
    questions = data["questions"]
    for q in questions:
        if not q.get("reviewed"):
            q["notes"] = q.get("notes", []) + ["Check: written answer not reviewed yet."]
        if q.get("media_url"):
            q["figure_url"] = q["media_url"]
            q["notes"] = [n for n in q.get("notes", []) if not n.startswith("Figure required")]
    return stage(chapter, questions, load_chapter_catalog(chapter_id),
                 (chapter.get("exemplar_questions") or "").strip(), (chapter.get("exemplar_answers") or "").strip(),
                 session_id=session_id)


def promote_chapter(chapter_id: str, session_id: Optional[str] = None) -> Dict[str, Any]:
    """Moves the session's verified staged rows into `questions` (batch 'exemplar') through the normal promotion."""
    from backend.services.supabase_service import get_supabase_client
    from backend.services.verification_batch_service import promote_verified_questions
    sid = session_id or exemplar_session_id(chapter_id)
    ids = [r["id"] for r in get_supabase_client().table("staged_questions").select("id").eq("session_id", sid)
           .eq("verified", True).execute().data or []]
    return promote_verified_questions(ids) if ids else {"status": "idle", "promoted_count": 0}


def stage(chapter: Dict[str, Any], questions: List[Dict[str, Any]], catalog: List[Dict[str, Any]],
          q_url: str, a_url: str, session_id: Optional[str] = None) -> Dict[str, Any]:
    """Converts descriptive questions into app types (v1 conversion) and stages everything; skips numbers already
    staged or promoted for this chapter."""
    from backend.services.exemplar_conversion import convert_multi_correct, convert_subjective_questions
    from backend.services.paper_editor import balance_answer_positions
    from backend.services.question_quality import prepare_for_verification
    from backend.services.supabase_service import get_supabase_client, save_staged_question

    sb = get_supabase_client()
    session_id = session_id or exemplar_session_id(chapter["id"])
    done = {r["question_number"] for r in sb.table("staged_questions").select("question_number")
            .eq("session_id", session_id).execute().data or []}
    for p in sb.table("questions").select("verification_data").eq("batch", "exemplar").execute().data or []:
        vd = p.get("verification_data") or {}
        if vd.get("source_session_id") == session_id:
            done.add(re.sub(r"-\d+$", "", str(vd.get("source_question_number") or "")))
    sources = [{"type": "open_source_qa", "title": f"NCERT Exemplar - {chapter.get('name')}", "url": q_url}]
    if a_url:
        sources.append({"type": "open_source_qa", "title": "NCERT Exemplar model answers", "url": a_url})

    staged_qs = []
    for q in questions:
        if q["number"] in done:
            continue
        ans = ({"answer": "(" + "), (".join(_letters(q["answer"])) + ")", "solution": ""} if q["kind"] != "subjective"
               else {"answer": clean_text(q["answer"]), "solution": ""})
        s = build_staged_question(q, ans, chapter, sources)
        s["import_notes"] = [n for n in s["import_notes"] if not n.startswith(("Official answer not found", "Figure required"))]
        s["import_notes"] += q["notes"]
        e = q.get("explanation") or {}
        s["explanation"] = {"summary": clean_text(e.get("summary")), "definition": "",
                            "common_mistake": clean_text(e.get("common_mistake")),
                            "steps": [{"step_number": i, "title": f"Step {i}", "text": clean_text(t)}
                                      for i, t in enumerate(e.get("steps") or [], 1)]}
        s.update({"subtopic_id": q.get("subtopic_id"), "subtopic_link": "llm_textbook", "difficulty_level": q["difficulty"],
                  "required_keywords": q["keywords"][:6], "answer_source": "ncert_model_answer" if q.get("model_answer")
                  else "derived_from_textbook", "out_of_current_ncert": not q["in_current_ncert"],
                  "textbook_evidence": q.get("evidence") or ""})
        staged_qs.append(s)

    staged_qs = [convert_multi_correct(s) if s["question_type"] == "mcq_multi" else s for s in staged_qs]
    subj = [i for i, s in enumerate(staged_qs) if s["question_type"] == "theory"]
    converted = convert_subjective_questions([staged_qs[i] for i in subj], catalog, chapter.get("name") or "") if subj else {}
    final = []
    for i, s in enumerate(staged_qs):
        # converted items inherit the parent's open checks (unreviewed answer, figure) and where its answer came from
        carry = [n for n in s["import_notes"] if n.startswith(("Check:", "Figure required"))]
        items = [{**c, "question_text": clean_text(c["question_text"]), "out_of_current_ncert": s["out_of_current_ncert"],
                  "answer_source": s["answer_source"], "textbook_evidence": s["textbook_evidence"],
                  "import_notes": c.get("import_notes", []) + carry} for c in converted.get(subj.index(i), [])] \
            if i in subj and subj.index(i) in converted else [s]
        final.extend(items)
    final, _ = balance_answer_positions(final)
    staged = parked = 0
    for s in final:
        s["editor_balanced"] = s.get("question_type") in ("mcq", "mtf")
        repaired, _c, issues = prepare_for_verification(s)
        s = {**s, **repaired}
        blocking = [n for n in s["import_notes"] if n.startswith(("Check:", "Figure required", "Not converted"))]
        blocking += [f"[LOCAL_CHECK] {x}" for x in issues] + [f"[LOCAL_CHECK] {x}" for x in s.pop("_problems", [])]
        s.pop("_raw_item", None)
        remarks = " ".join(blocking) or ("Exemplar v2: answered from the current NCERT textbook"
                                         + (" and NCERT's model answer" if s.get("answer_source") == "ncert_model_answer" else "")
                                         + "; independent check agreed.")
        vdata = {"status": "needs_review" if blocking else "passed", "remarks": remarks, "needs_human_review": bool(blocking),
                 "out_of_current_ncert": bool(s.get("out_of_current_ncert")), "regeneration_attempts": 0,
                 "history": [{"timestamp": datetime.utcnow().isoformat(), "source": "exemplar_v2",
                              "status": "parked" if blocking else "passed", "remarks": remarks}]}
        s.update({"verified": None if blocking else True, "verification_data": vdata, "session_id": session_id})
        save_staged_question(session_id=session_id, question_data=s, question_number=s["question_number"],
                             page_number=s.get("page_number") or "", verified=s["verified"], verification_data=vdata,
                             sources=sources)
        staged += 1
        parked += bool(blocking)
    return {"staged": staged, "parked_for_review": parked, "skipped_existing": len(questions) - len(staged_qs)}


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))
    cmd, chapter_arg = sys.argv[1], sys.argv[2]
    sess = sys.argv[sys.argv.index("--session") + 1] if "--session" in sys.argv else None
    run = {"read": lambda: read_chapter(chapter_arg), "stage": lambda: stage_chapter(chapter_arg, sess),
           "promote": lambda: promote_chapter(chapter_arg, sess)}[cmd]
    print(json.dumps(run(), indent=1, default=str))
