"""
Experiment: pull every NCERT Exemplar question and its printed answer out of the chapter PDFs two ways.

  A. Muse (LLM)   copies each question, its options and its printed answer verbatim.
  B. Code + Jev   code cuts the PDF text into lines and numbered entries; Jev (TypeSafe System One) only
                  answers narrow questions about them: what kind of line is this (keep / figure label /
                  page header), what type of question is this, does this answer fit this question.
                  Jev never writes text, so every character of B's output comes from the PDF itself.

Both start from the same free Python text (pypdf text layer, local Tesseract OCR for scanned pages).

    python scripts/jev_exemplar_experiment.py                      # Class 11 Physics chapters with both PDFs
    python scripts/jev_exemplar_experiment.py --chapter <uuid> --rerun muse,jev
    python scripts/jev_exemplar_experiment.py --report-only

Results (local only, nothing is written to Supabase):
    backend/data/experiments/jev_extraction/<chapter_id>/{pages,muse,jev,usage,review}.json
    backend/static/reports/jev_extraction.html  (http://127.0.0.1:8000/static/reports/jev_extraction.html)
"""

import argparse
import html
import json
import os
import re
import sys
import time
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))

OUT_DIR = os.path.join(ROOT, "backend", "data", "experiments", "jev_extraction")
REPORT_PATH = os.path.join(ROOT, "backend", "static", "reports", "jev_extraction.html")
PHYSICS_11 = "69419330-7649-4e34-88b1-acd420b810bb"

MUSE_MODEL = "muse-spark-1.3-contributor"
JEV_MODEL = "jev-1.13.0"  # pinned, so thresholds read here stay valid when jev-latest moves
MUSE_PRICE = (0.10, 0.20)  # $ per 1M tokens (input, output)
JEV_PRICE = (0.042, 0.0)   # $ per 1M tokens: $42 per billion input, output free
PAGES_PER_CALL = 3

SECTION_RE = re.compile(r"^(MCQ\s*I{1,2}|VSA|SA|LA)$", re.I)
CHAPTER_RE = re.compile(r"^Chapter\s+(\d{1,2})\b", re.I)
ENTRY_RE = re.compile(r"^(\d{1,2})\.(\d{1,2})(?=\s|$)\s*(.*)$")
Q_START_RE = re.compile(r"^(?:\S{1,3}\s+)?(\d{1,2})\.(\d{1,2})(?=\s|$)\s*(.*)$")  # OCR can leave 'Z| ' before the number
LETTERS_ONLY_RE = re.compile(r"^[\s(),a-e]*(?:and[\s(),a-e]*)*$", re.I)


# ---------------------------------------------------------------------------
# shared input: free Python text
# ---------------------------------------------------------------------------

def load_pages(chapter: Dict[str, Any], folder: str) -> Dict[str, Any]:
    path = os.path.join(folder, "pages.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from backend.services.chapter_sources import load_pdf_bytes
    from backend.services.exemplar_text import read_page_texts
    out = {}
    for kind, col in (("questions", "exemplar_questions"), ("answers", "exemplar_answers")):
        texts, report = read_page_texts(load_pdf_bytes(chapter[col]))
        out[kind] = {"url": chapter[col], "pages": texts, "read": report}
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


def to_lines(pages: List[str]) -> List[Dict[str, Any]]:
    lines = []
    for p, text in enumerate(pages, 1):
        for raw in (text or "").split("\n"):
            t = re.sub(r"[ \t]+", " ", raw).strip()
            if t:
                lines.append({"id": f"L{len(lines):03d}", "page": p, "text": t})
    return lines


def chapter_prefix(lines: List[Dict[str, Any]]) -> Optional[str]:
    counts: Dict[str, int] = {}
    for ln in lines:
        m = ENTRY_RE.match(ln["text"])
        if m:
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    return max(counts, key=counts.get) if counts else None


def qkey(number: Any) -> str:
    """'4.12' -> '12', 'Q. 12' -> '12'."""
    s = str(number or "")
    m = re.search(r"\d+\.(\d+)", s) or re.search(r"(\d+)", s)
    return str(int(m.group(1))) if m else s.strip()


def norm(s: Any) -> str:
    return re.sub(r"\s+", " ", str(s or "")).strip()


# ---------------------------------------------------------------------------
# A. Muse: verbatim copy
# ---------------------------------------------------------------------------

MUSE_SYSTEM = ("You copy exam questions from book text into strict JSON. Never fix, reword, re-space or reformat "
               "anything: copy the characters exactly as they appear, including broken symbols and equations.")

MUSE_PROMPT = """QUESTION BOOK, pages {start}-{end} (PDF text layer or OCR; each page starts with "=== Page N ===").
Text after "=== Continues on next page ===" is only context for a question that runs over the page break;
do not start new questions from it.

{questions}

ANSWER BOOK (the whole answers file; it can also hold the end of the previous chapter and the start of the next one):

{answers}

For EVERY question that starts on pages {start}-{end} of the QUESTION BOOK, in order, return a JSON array of objects:
- "number": as printed, e.g. "4.12"
- "section": the heading it sits under, as printed ("MCQ I", "MCQ II", "VSA", "SA", "LA")
- "type": "single_correct" | "multiple_correct" | "matching" | "subjective"
- "stem": the question text exactly as printed, without the options. Keep sub-parts, Column I / Column II tables and
  printed hints. Leave out page headers/footers, chapter titles, page numbers and figure labels (isolated letters or
  numbers that belong to a diagram, and "Fig. 4.1" captions that stand on their own line).
- "options": for multiple-choice questions, each option exactly as printed without its "(a)" label; [] otherwise
- "answer": the answer printed for THIS question number in the ANSWER BOOK, under THIS chapter, copied exactly (all of
  its lines, without the question number, leaving out figure labels); "" when no answer is printed for it.
Copy exactly: do not correct spelling, spacing, symbols or equations. Return ONLY the JSON array."""


def run_muse(pages: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    import json_repair
    from backend.services.llm_generation_service import clean_json_text
    from backend.services.llm_providers import get_chat_client

    client = get_chat_client("meta")
    qpages, apages = pages["questions"]["pages"], pages["answers"]["pages"]
    answers = "\n\n".join(f"=== Answers page {i} ===\n{t}" for i, t in enumerate(apages, 1))
    items, usage = [], []
    for start in range(1, len(qpages) + 1, PAGES_PER_CALL):
        end = min(start + PAGES_PER_CALL - 1, len(qpages))
        body = "\n\n".join(f"=== Page {n} ===\n{qpages[n - 1]}" for n in range(start, end + 1))
        if end < len(qpages):
            body += f"\n\n=== Continues on next page ===\n{qpages[end][:1500]}"
        prompt = MUSE_PROMPT.format(start=start, end=end, questions=body, answers=answers)
        t0 = time.perf_counter()
        resp = client.chat.completions.create(
            model=MUSE_MODEL, temperature=0, reasoning_effort="low",
            messages=[{"role": "system", "content": MUSE_SYSTEM}, {"role": "user", "content": prompt}])
        u = resp.usage
        details = getattr(u, "completion_tokens_details", None)
        usage.append({"stage": f"pages {start}-{end}", "input_tokens": u.prompt_tokens,
                      "output_tokens": u.completion_tokens,
                      "reasoning_tokens": getattr(details, "reasoning_tokens", None) if details else None,
                      "seconds": round(time.perf_counter() - t0, 2)})
        parsed = json_repair.repair_json(clean_json_text(resp.choices[0].message.content or ""), return_objects=True)
        if isinstance(parsed, dict):
            parsed = next((v for v in parsed.values() if isinstance(v, list)), [])
        got = [p for p in parsed if isinstance(p, dict)] if isinstance(parsed, list) else []
        print(f"   muse pages {start}-{end}: {len(got)} questions, {u.prompt_tokens} in / {u.completion_tokens} out")
        items += got
    for it in items:
        it["key"] = qkey(it.get("number"))
    return items, usage


# ---------------------------------------------------------------------------
# B. Code + Jev
# ---------------------------------------------------------------------------

Q_LINE_CRITERIA = {
    "question_text": "Part of an exam question's own printed wording: a sentence of the question, an option such as "
                     "'(b) 90°', a sub-part, a Column I / Column II row, or an equation that belongs to the question "
                     "(equations may be garbled into scattered symbols by the PDF text layer)",
    "hint": "A hint or note printed with a question, e.g. '(Hint: ...)' or a line continuing such a hint",
    "figure_label": "Text drawn inside a figure or diagram: isolated axis letters, point names, arrows, lone numbers "
                    "or symbols, or a caption such as 'Fig. 4.2' standing on its own line",
    "page_furniture": "Running page header or footer: the book title, chapter number or title, a page number, "
                      "or the edition year such as '2025-26'",
}
A_LINE_CRITERIA = {
    "answer_text": "Part of a printed answer or solution: an option letter, a value with units, a sentence of the "
                   "solution, or an equation line of the working (may be garbled into scattered symbols)",
    "figure_label": "Text drawn inside a figure: isolated axis letters, point names, lone symbols or numbers that "
                    "label a diagram rather than continue the working",
    "page_furniture": "Running page header or footer: 'Answers', the book title, a page number, or the edition year "
                      "such as '2025-26'",
}
TYPE_CRITERIA = {
    "single_correct": "A multiple-choice question with options (a)-(d) where exactly one option is the answer",
    "multiple_correct": "A multiple-choice question whose wording allows more than one option to be correct, e.g. "
                        "'which of the following are...', 'choose the correct statement(s)', 'tick the right choices'",
    "matching": "Asks to match the items of Column I with the items of Column II",
    "subjective": "Has no options: the student writes an explanation, derivation, sketch or numerical working",
}
KEEP_Q = {"question_text", "hint"}
UNSURE = 0.7  # a Jev line label below this confidence is shown to the reviewer


class Jev:
    def __init__(self):
        from typesafe_sdk import TypeSafeClient
        self.client = TypeSafeClient(api_key=os.environ["JEV_API_KEY"].strip(), model=JEV_MODEL, timeout=120.0)
        self.usage: List[Dict[str, Any]] = []

    def ask(self, stage: str, state: Any, questions: Dict[str, Any], per_request: int = 60) -> Dict[str, Any]:
        answers: Dict[str, Any] = {}
        keys = list(questions)
        for i in range(0, len(keys), per_request):
            chunk = {k: questions[k] for k in keys[i:i + per_request]}
            t0 = time.perf_counter()
            r = self.client.system_one(state=state, questions=chunk)
            self.usage.append({"stage": stage, "questions": len(chunk), "input_tokens": r.usage.input_tokens,
                               "output_tokens": r.usage.output_tokens, "seconds": round(time.perf_counter() - t0, 2)})
            answers.update(r.answers)
        return answers


def tagged(lines: List[Dict[str, Any]], marks: Optional[Dict[str, str]] = None) -> str:
    marks = marks or {}
    return "\n".join(f"{ln['id']}| {marks.get(ln['id'], '')}{ln['text']}" for ln in lines)


def code_label(text: str, pos: int, n_on_page: int, keep: str) -> Optional[str]:
    """Direct evidence stays in code: only lines these rules cannot settle are sent to Jev."""
    t = re.sub(r"^\[[A-Z ]+\]\s*", "", text)
    edge = pos < 3 or pos >= n_on_page - 3
    if re.fullmatch(r"\d{4}\s*[-–]\s*\d{2}", t) or (edge and re.fullmatch(r"\d{2,3}", t)):
        return "page_furniture"  # edition year, printed page number
    if pos < 2:
        return None  # page tops hold headers, and OCR turns them into word-like junk: let Jev judge
    if re.match(r"\([a-d]\)\s+(?!\([a-d]\))\S", t):
        return keep  # an option line ('(a) (b)' on its own is a figure label)
    if len({w.lower() for w in re.findall(r"[A-Za-z]{3,}", t)}) >= 5:
        return keep  # running prose
    return None


def classify_lines(jev: Jev, lines: List[Dict[str, Any]], skip: set, criteria: Dict[str, str], book: str,
                   stage: str) -> Dict[str, Dict[str, Any]]:
    """One Choice per line that code cannot decide, one request per page (the page is the state)."""
    from typesafe_sdk import Choice
    keep = next(iter(criteria))
    out: Dict[str, Dict[str, Any]] = {}
    for page in sorted({ln["page"] for ln in lines}):
        on_page = [ln for ln in lines if ln["page"] == page]
        todo = []
        for pos, ln in enumerate(on_page):
            if ln["id"] in skip:
                continue
            by_code = code_label(ln["text"], pos, len(on_page), keep)
            if by_code:
                out[ln["id"]] = {"label": by_code, "confidence": 1.0, "by": "code"}
            else:
                todo.append(ln)
        if not todo:
            continue
        qs = {ln["id"]: Choice(instructions=f"What is line {ln['id']} on this page of {book}?", criteria=criteria)
              for ln in todo}
        ans = jev.ask(f"{stage} p{page}", tagged(on_page), qs)
        for ln in todo:
            a = ans.get(ln["id"])
            if a is not None:
                out[ln["id"]] = {"label": a.choice, "confidence": round(a.confidence, 3), "by": "jev",
                                 "p": {k: round(v, 3) for k, v in a.probabilities.items()}}
    return out


def split_options(text: str) -> Tuple[str, List[str]]:
    m = re.search(r"(?:^|\s)\(a\)(?=\s|$)", text)
    if not m:
        return text.strip(), []
    stem, rest = text[:m.start()].strip(), text[m.start():]
    parts = re.split(r"(?:^|\s)\([a-d]\)(?=\s|$)", rest)
    return stem, [p.strip() for p in parts if p.strip()]


def section_type(section: str, stem: str) -> str:
    s = (section or "").upper().replace(" ", "")
    if s == "MCQI":
        return "single_correct"
    if s == "MCQII":
        return "multiple_correct"
    return "matching" if re.search(r"column\s*I", stem, re.I) else "subjective"


def run_jev(pages: Dict[str, Any]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    from typesafe_sdk import Choice, Noul, NoulCriteria
    jev = Jev()

    # --- questions: code finds numbered starts and section headings; Jev labels every other line ---
    qlines = to_lines(pages["questions"]["pages"])
    prefix = chapter_prefix(qlines)
    starts, headings, expected = {}, {}, 1
    for ln in qlines:
        m = Q_START_RE.match(ln["text"])
        if m and m.group(1) == prefix and 0 < int(m.group(2)) - expected + 1 <= 3:  # numbering must move forward
            starts[ln["id"]] = (m.group(2), m.group(3))
            expected = int(m.group(2)) + 1
        elif SECTION_RE.match(ln["text"]):
            headings[ln["id"]] = ln["text"]
    marks = {**{k: "[QUESTION START] " for k in starts}, **{k: "[SECTION] " for k in headings}}
    qlabels = classify_lines(jev, [{**ln, "text": marks.get(ln["id"], "") + ln["text"]} for ln in qlines],
                             set(starts) | set(headings), Q_LINE_CRITERIA, "a physics exam question book",
                             "question lines")

    questions: List[Dict[str, Any]] = []
    section, cur = "", None
    for ln in qlines:
        if ln["id"] in headings:
            section = headings[ln["id"]]
            continue
        if ln["id"] in starts:
            num, rest = starts[ln["id"]]
            cur = {"number": f"{prefix}.{num}", "key": str(int(num)), "section": section, "page": ln["page"],
                   "kept": [rest] if rest else [], "dropped": [], "unsure": []}
            questions.append(cur)
            continue
        if cur is None:
            continue
        lab = qlabels.get(ln["id"], {"label": "question_text", "confidence": 0.0})
        if lab.get("by") == "jev" and lab["confidence"] < UNSURE:
            cur["unsure"].append({"text": ln["text"], "label": lab["label"], "confidence": lab["confidence"],
                                  "kept": lab["label"] in KEEP_Q})
        if lab["label"] in KEEP_Q:
            cur["kept"].append(ln["text"])
        else:
            cur["dropped"].append({"text": ln["text"], **lab})
    for q in questions:
        text = "\n".join(q.pop("kept"))
        q["type_by_section"] = section_type(q["section"], text)
        if q["type_by_section"] in ("single_correct", "multiple_correct"):
            q["stem"], q["options"] = split_options(text)
        else:
            q["stem"], q["options"] = text, []

    # Jev: question type from the wording alone (no section heading), to see if headings could be done without
    tq = {q["key"]: Choice(instructions=f"What type of exam question is `questions.q{q['key']}`?", criteria=TYPE_CRITERIA)
          for q in questions}
    state = {"questions": {f"q{q['key']}": {"stem": q["stem"], "options": q["options"]} for q in questions}}
    for k, a in jev.ask("question type", state, tq, per_request=20).items():
        q = next(x for x in questions if x["key"] == k)
        q["type_by_jev"], q["type_confidence"] = a.choice, round(a.confidence, 3)

    # --- answers: code finds 'Chapter N' headings and numbered entries; Jev labels the other lines ---
    alines = to_lines(pages["answers"]["pages"])
    entries, a_heads, chapter_in_force, last = {}, {}, None, {}
    for ln in alines:
        mc = CHAPTER_RE.match(ln["text"])
        m = ENTRY_RE.match(ln["text"])
        if mc:
            chapter_in_force = mc.group(1)
            a_heads[ln["id"]] = ln["text"]
        elif m and prefix and abs(int(m.group(1)) - int(prefix)) <= 1 \
                and (m.group(1) not in last or 0 < int(m.group(2)) - last[m.group(1)] <= 5):
            # the chapter must be ours or a neighbour and numbering must move forward: a working line such as
            # '0.5 s ...' or '3.5 m/s ...' is not a new entry
            entries[ln["id"]] = (m.group(1), m.group(2), m.group(3), chapter_in_force)
            last[m.group(1)] = int(m.group(2))
    amarks = {**{k: "[ANSWER START] " for k in entries}, **{k: "[CHAPTER] " for k in a_heads}}
    alabels = classify_lines(jev, [{**ln, "text": amarks.get(ln["id"], "") + ln["text"]} for ln in alines],
                             set(entries) | set(a_heads), A_LINE_CRITERIA, "a physics exam answer book",
                             "answer lines")
    answers: Dict[str, Dict[str, Any]] = {}
    cur = None
    for ln in alines:
        if ln["id"] in a_heads:
            cur = None
            continue
        if ln["id"] in entries:
            ch, num, rest, heading_ch = entries[ln["id"]]
            cur = None
            if ch == prefix:  # the printed number carries the chapter; the heading is only a cross-check
                cur = {"number": f"{ch}.{num}", "kept": [rest] if rest else [], "dropped": [], "unsure": [], "page": ln["page"],
                       "heading_agrees": heading_ch in (None, ch)}
                answers[str(int(num))] = cur
            continue
        if cur is None:
            continue
        lab = alabels.get(ln["id"], {"label": "answer_text", "confidence": 0.0})
        if lab.get("by") == "jev" and lab["confidence"] < UNSURE:
            cur["unsure"].append({"text": ln["text"], "label": lab["label"], "confidence": lab["confidence"],
                                  "kept": lab["label"] == "answer_text"})
        (cur["kept"] if lab["label"] == "answer_text" else cur["dropped"]).append(
            ln["text"] if lab["label"] == "answer_text" else {"text": ln["text"], **lab})
    for a in answers.values():
        a["text"] = "\n".join(a.pop("kept"))
    for q in questions:
        a = answers.get(q["key"])
        q["answer"] = a["text"] if a else ""
        q["answer_dropped"] = a["dropped"] if a else []
        q["unsure"] = q["unsure"] + (a["unsure"] if a else [])

    # Jev check 1: with numbers, does the matched answer fit the question?
    fit_q, fit_state = {}, {}
    for q in questions:
        if q["answer"].strip():
            fit_state[f"q{q['key']}"] = {"question": q["stem"], "options": q["options"], "answer": q["answer"]}
            fit_q[q["key"]] = Noul(
                instructions=f"Is `pairs.q{q['key']}.answer` an answer to `pairs.q{q['key']}.question`?",
                criteria=NoulCriteria(
                    true="It responds to what this question asks: an option letter for a multiple-choice question, "
                         "column matches for a matching question, or a value, statement or working about the quantity asked",
                    false="It is about a different question, a different situation or a different quantity"))
    for k, a in jev.ask("answer fits question", {"pairs": fit_state}, fit_q, per_request=20).items():
        next(x for x in questions if x["key"] == k)["answer_fit"] = round(a.noul, 3)

    # Jev check 2: blind matching -- without numbers, can Jev find each written answer among all of them?
    pool = {f"A{i + 1:02d}": a for i, a in enumerate(v for v in answers.values() if not LETTERS_ONLY_RE.match(v["text"]))}
    criteria = {k: a["text"][:220] for k, a in pool.items()}
    criteria["none"] = "No answer in this list responds to the question"
    blind_q = {q["key"]: Choice(instructions="Which printed answer responds to `question`?", criteria=criteria)
               for q in questions if q["type_by_section"] in ("subjective", "matching")}
    for key, question in blind_q.items():
        q = next(x for x in questions if x["key"] == key)
        a = jev.ask("blind answer match", {"question": q["stem"]}, {key: question})[key]
        truth = next((k for k, v in pool.items() if v["number"] == q["number"]), "none")
        q["blind"] = {"choice": a.choice, "confidence": round(a.confidence, 3), "truth": truth,
                      "correct": a.choice == truth,
                      "chosen_number": pool[a.choice]["number"] if a.choice in pool else "none"}

    result = {"prefix": prefix, "questions": questions, "line_labels": {"questions": qlabels, "answers": alabels},
              "lines": {"questions": qlines, "answers": alines}}
    return result, jev.usage


# ---------------------------------------------------------------------------
# comparison + report
# ---------------------------------------------------------------------------

def sim(a: Any, b: Any) -> float:
    a, b = norm(a), norm(b)
    if not a and not b:
        return 1.0
    return round(SequenceMatcher(None, a, b).ratio(), 3)


def cost(usage: List[Dict[str, Any]], price: Tuple[float, float]) -> Dict[str, Any]:
    tin = sum(u["input_tokens"] or 0 for u in usage)
    tout = sum(u["output_tokens"] or 0 for u in usage)
    return {"calls": len(usage), "input_tokens": tin, "output_tokens": tout,
            "reasoning_tokens": sum(u.get("reasoning_tokens") or 0 for u in usage),
            "seconds": round(sum(u["seconds"] for u in usage), 1),
            "usd": tin / 1e6 * price[0] + tout / 1e6 * price[1]}


def compare(muse: List[Dict[str, Any]], jev: Dict[str, Any]) -> List[Dict[str, Any]]:
    by_m = {m["key"]: m for m in muse}
    by_j = {q["key"]: q for q in jev["questions"]}
    rows = []
    for k in sorted(set(by_m) | set(by_j), key=lambda x: (not x.isdigit(), int(x) if x.isdigit() else 0, x)):
        m, j = by_m.get(k, {}), by_j.get(k, {})
        rows.append({"key": k, "number": j.get("number") or m.get("number"), "muse": m, "jev": j,
                     "stem_sim": sim(m.get("stem"), j.get("stem")),
                     "options_sim": sim(" | ".join(m.get("options") or []), " | ".join(j.get("options") or [])),
                     "answer_sim": sim(m.get("answer"), j.get("answer")),
                     "type_agree": (m.get("type") == j.get("type_by_section")) if m and j else None})
    return rows


def word_diff(a: str, b: str) -> Tuple[str, str]:
    """HTML for a and b with the words the other side lacks highlighted."""
    wa, wb = str(a or "").split(), str(b or "").split()
    sm = SequenceMatcher(None, wa, wb, autojunk=False)
    oa, ob = [], []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        ta, tb = html.escape(" ".join(wa[i1:i2])), html.escape(" ".join(wb[j1:j2]))
        if op == "equal":
            oa.append(ta)
            ob.append(tb)
        else:
            if ta:
                oa.append(f"<mark>{ta}</mark>")
            if tb:
                ob.append(f"<mark>{tb}</mark>")
    return " ".join(oa), " ".join(ob)


def render_side(q: Dict[str, Any], other: Dict[str, Any], who: str) -> str:
    if not q:
        return '<div class="missing">not extracted</div>'
    stem, _ = word_diff(q.get("stem"), other.get("stem"))
    ans, _ = word_diff(q.get("answer"), other.get("answer"))
    o_opts = other.get("options") or []
    opts = "".join(f"<li>{word_diff(o, o_opts[i] if i < len(o_opts) else '')[0]}</li>"
                   for i, o in enumerate(q.get("options") or []))
    typ = q.get("type") if who == "muse" else q.get("type_by_section")
    meta = f'<span class="badge">{html.escape(str(typ or "?"))}</span>'
    if who == "jev":
        tj = q.get("type_by_jev")
        meta += (f' <span class="badge {"ok" if tj == typ else "warn"}" title="Jev type from wording only">'
                 f'jev: {html.escape(str(tj))} {q.get("type_confidence", 0):.2f}</span>')
        if "answer_fit" in q:
            f = q["answer_fit"]
            meta += f' <span class="badge {"ok" if f >= 0.5 else "warn"}" title="Jev: does the answer fit?">fit {f:.2f}</span>'
        if q.get("blind"):
            b = q["blind"]
            meta += (f' <span class="badge {"ok" if b["correct"] else "bad"}" title="Jev matched the answer without '
                     f'numbers">blind: {html.escape(b["chosen_number"])} {b["confidence"]:.2f}</span>')
    if who == "jev" and q.get("unsure"):
        tip = html.escape("; ".join(f"{'kept' if u['kept'] else 'dropped'} '{u['text']}' ({u['label']} {u['confidence']:.2f})"
                                    for u in q["unsure"]))
        meta += f' <span class="badge warn" title="{tip}">{len(q["unsure"])} unsure line(s)</span>'
    dropped = ""
    if who == "jev" and (q.get("dropped") or q.get("answer_dropped")):
        items = "".join(f'<li><code>{html.escape(d["text"])}</code> <span class="dim">{d["label"]} · '
                        f'{d.get("by", "jev")} {d["confidence"]:.2f}</span></li>' for d in (q.get("dropped") or []) + (q.get("answer_dropped") or []))
        dropped = f'<details><summary>{len(q.get("dropped") or []) + len(q.get("answer_dropped") or [])} line(s) Jev dropped</summary><ul class="dropped">{items}</ul></details>'
    return (f'<div class="meta">{meta}</div><div class="stem">{stem}</div>'
            + (f'<ol type="a" class="opts">{opts}</ol>' if opts else "")
            + f'<div class="ans"><b>Answer</b><div>{ans or "<i>none</i>"}</div></div>{dropped}')


def build_report() -> None:
    chapters = []
    for cid in sorted(os.listdir(OUT_DIR)) if os.path.isdir(OUT_DIR) else []:
        folder = os.path.join(OUT_DIR, cid)
        need = ["muse.json", "jev.json", "usage.json", "meta.json"]
        if not all(os.path.exists(os.path.join(folder, f)) for f in need):
            continue
        load = lambda f: json.load(open(os.path.join(folder, f), encoding="utf-8"))  # noqa: E731
        review = load("review.json") if os.path.exists(os.path.join(folder, "review.json")) else {}
        chapters.append((load("meta.json"), load("muse.json"), load("jev.json"), load("usage.json"), review,
                         load("pages.json")))

    body = []
    for meta, muse, jev, usage, review, pages in chapters:
        rows = compare(muse, jev)
        mc, jc = cost(usage["muse"], MUSE_PRICE), cost(usage["jev"], JEV_PRICE)
        n_m, n_j = len(muse), len(jev["questions"])
        blind = [q["blind"] for q in jev["questions"] if q.get("blind")]
        tj = [q for q in jev["questions"] if q.get("type_by_jev")]
        verdicts = review.get("questions", {})
        tally: Dict[str, int] = {}
        for v in verdicts.values():
            for f in ("stem", "options", "answer"):
                if v.get(f):
                    tally[f"{f}:{v[f]}"] = tally.get(f"{f}:{v[f]}", 0) + 1

        def stat(label, value, note=""):
            return f'<div class="stat"><div class="v">{value}</div><div class="l">{label}</div><div class="n">{note}</div></div>'

        ratio = (mc["usd"] / jc["usd"]) if jc["usd"] else 0
        core = cost([u for u in usage["jev"] if u["stage"].endswith(tuple(f" p{i}" for i in range(1, 200)))], JEV_PRICE)
        stats = "".join([
            stat("Muse cost", f"${mc['usd']:.4f}", f"{mc['calls']} calls · {mc['input_tokens']:,} in · {mc['output_tokens']:,} out"
                 + (f" ({mc['reasoning_tokens']:,} reasoning)" if mc["reasoning_tokens"] else "") + f" · {mc['seconds']}s"),
            stat("Jev cost, all", f"${jc['usd']:.5f}", f"{jc['calls']} calls · {jc['input_tokens']:,} in (output free) · "
                 f"{jc['seconds']}s · includes the type, answer-fit and blind-match checks"),
            stat("Jev cost, extraction only", f"${core['usd']:.5f}", f"line labelling: {core['calls']} calls · "
                 f"{core['input_tokens']:,} in · {core['seconds']}s"),
            stat("Cost ratio", f"{ratio:.1f}×" if ratio else "–", "Muse ÷ Jev (all)"),
            stat("Questions found", f"{n_m} / {n_j}", "Muse / code + Jev"),
            stat("Stems identical", f"{sum(r['stem_sim'] >= 0.999 for r in rows)} / {len(rows)}",
                 f"median similarity {sorted(r['stem_sim'] for r in rows)[len(rows) // 2]:.2f}" if rows else ""),
            stat("Answers identical", f"{sum(r['answer_sim'] >= 0.999 for r in rows)} / {len(rows)}", "whitespace ignored"),
            stat("Jev type from wording", f"{sum(q['type_by_jev'] == q['type_by_section'] for q in tj)} / {len(tj)}",
                 "agrees with the section heading"),
            stat("Jev blind answer match", f"{sum(b['correct'] for b in blind)} / {len(blind)}",
                 "written answers matched without numbers"),
        ])
        review_block = ""
        if review:
            review_block = (f'<section class="review"><h3>Claude\'s check against the PDF text</h3>'
                            f'<p>{html.escape(review.get("summary", ""))}</p>'
                            f'<p class="dim">{" · ".join(f"{k} {v}" for k, v in sorted(tally.items()))}</p></section>')
        trs = []
        for r in rows:
            v = verdicts.get(r["key"], {})
            vtxt = "".join(f'<div><b>{f}</b>: {html.escape(v[f])}</div>' for f in ("stem", "options", "answer") if v.get(f))
            if v.get("note"):
                vtxt += f'<div class="note">{html.escape(v["note"])}</div>'
            simtxt = (f'stem {r["stem_sim"]:.2f}<br>opts {r["options_sim"]:.2f}<br>ans {r["answer_sim"]:.2f}'
                      + ("" if r["type_agree"] in (None, True) else '<br><span class="bad">type differs</span>'))
            trs.append(f'<tr id="q{r["key"]}"><td class="num">{html.escape(str(r["number"]))}<div class="sim">{simtxt}</div>'
                       f'{vtxt and "<div class=verdict>" + vtxt + "</div>"}</td>'
                       f'<td data-label="A · Muse">{render_side(r["muse"], r["jev"], "muse")}</td>'
                       f'<td data-label="B · Code + Jev">{render_side(r["jev"], r["muse"], "jev")}</td></tr>')
        raw = "".join(f'<details><summary>{kind} page {i}</summary><pre>{html.escape(t)}</pre></details>'
                      for kind in ("questions", "answers") for i, t in enumerate(pages[kind]["pages"], 1))
        body.append(f"""<section class="chapter"><h2>{html.escape(meta['name'])}</h2>
<p class="dim">Questions PDF: {len(pages['questions']['pages'])} pages · Answers PDF: {len(pages['answers']['pages'])} pages ·
OCR pages: questions {pages['questions']['read'].get('ocr')}, answers {pages['answers']['read'].get('ocr')} · run {html.escape(meta.get('run_at', ''))}</p>
<div class="stats">{stats}</div>{review_block}
<div class="tablewrap"><table><thead><tr><th>#</th><th>A · Muse (LLM copies text)</th><th>B · Code + Jev (text is the PDF's own)</th></tr></thead>
<tbody>{''.join(trs)}</tbody></table></div>
<h3>Raw Python text (the input both methods got)</h3>{raw}</section>""")

    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Exemplar Extraction Comparison</title><style>
:root{{--bg:#f7f7f5;--card:#fff;--text:#1d1d1b;--dim:#6b6b66;--line:#e2e2dc;--mark:#fde68a;--ok:#15803d;--warn:#b45309;--bad:#b91c1c;--badge:#eeeee8}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#161615;--card:#1f1f1d;--text:#ecece8;--dim:#9a9a93;--line:#34342f;--mark:#6b5310;--ok:#4ade80;--warn:#fbbf24;--bad:#f87171;--badge:#2c2c28}}}}
:root[data-theme="dark"]{{--bg:#161615;--card:#1f1f1d;--text:#ecece8;--dim:#9a9a93;--line:#34342f;--mark:#6b5310;--ok:#4ade80;--warn:#fbbf24;--bad:#f87171;--badge:#2c2c28}}
body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}}
main{{max-width:1400px;margin:0 auto;padding:24px 16px}} h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:18px;margin:28px 0 4px}}
.dim{{color:var(--dim)}} .stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px;margin:14px 0}}
.stat{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px}} .stat .v{{font-size:20px;font-weight:600;font-variant-numeric:tabular-nums}}
.stat .l{{font-weight:500}} .stat .n{{color:var(--dim);font-size:12px}}
.tablewrap{{overflow-x:auto}} table{{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);min-width:760px}}
th,td{{border-bottom:1px solid var(--line);padding:10px;vertical-align:top;text-align:left}} th{{position:sticky;top:0;background:var(--card)}}
td.num{{width:130px;font-weight:600}} .sim{{font-weight:400;font-size:12px;color:var(--dim);margin-top:4px}}
.stem{{white-space:pre-wrap}} mark{{background:var(--mark);color:inherit;border-radius:2px}} .opts{{margin:6px 0 6px 18px;padding:0}}
.ans{{margin-top:8px;padding:6px 8px;border-left:3px solid var(--line);white-space:pre-wrap}}
.badge{{display:inline-block;background:var(--badge);border-radius:4px;padding:0 6px;font-size:12px;margin:0 4px 4px 0}}
.badge.ok{{color:var(--ok)}} .badge.warn{{color:var(--warn)}} .badge.bad,.bad{{color:var(--bad)}}
.missing{{color:var(--bad);font-style:italic}} .verdict{{font-weight:400;font-size:12px;margin-top:8px}} .note{{color:var(--dim)}}
details{{margin-top:6px}} summary{{cursor:pointer;color:var(--dim);font-size:12px}} .dropped{{font-size:12px;margin:4px 0;padding-left:18px}}
pre{{white-space:pre-wrap;background:var(--card);border:1px solid var(--line);padding:10px;border-radius:6px}}
@media (max-width:900px){{table{{min-width:0}} thead{{display:none}} tr,td{{display:block}} td.num{{width:auto;border-bottom:0}}
td[data-label]::before{{content:attr(data-label);display:block;font-size:12px;font-weight:600;color:var(--dim);margin-bottom:4px}}}}
.review{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:4px 14px;margin:10px 0}}
</style></head><body><main>
<h1>Exemplar extraction: Muse vs code + Jev</h1>
<p class="dim">Same input for both: the PDF text Python extracts for free. Highlighted words are where the two outputs differ.
Prices: Muse contributor $0.10 / $0.20 per 1M input / output tokens; Jev $42 per 1B input tokens, output free.</p>
{''.join(body) or '<p>No results yet: run scripts/jev_exemplar_experiment.py</p>'}
</main></body></html>"""
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"report -> {REPORT_PATH}")


# ---------------------------------------------------------------------------

def target_chapters(chapter_id: Optional[str]) -> List[Dict[str, Any]]:
    from backend.services.supabase_service import get_supabase_client
    q = get_supabase_client().table("chapters").select("id,name,sequence_order,exemplar_questions,exemplar_answers")
    q = q.eq("id", chapter_id) if chapter_id else q.eq("subject_id", PHYSICS_11)
    rows = q.order("sequence_order").execute().data or []
    return [r for r in rows if (r.get("exemplar_questions") or "").strip() and (r.get("exemplar_answers") or "").strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapter")
    ap.add_argument("--rerun", default="", help="comma list: muse,jev,pages")
    ap.add_argument("--report-only", action="store_true")
    args = ap.parse_args()
    if not args.report_only:
        rerun = {x.strip() for x in args.rerun.split(",") if x.strip()}
        chapters = target_chapters(args.chapter)
        print(f"{len(chapters)} chapter(s) with both exemplar PDFs")
        for ch in chapters:
            folder = os.path.join(OUT_DIR, ch["id"])
            os.makedirs(folder, exist_ok=True)
            if "pages" in rerun and os.path.exists(os.path.join(folder, "pages.json")):
                os.remove(os.path.join(folder, "pages.json"))
            print(f"== {ch['name']}")
            pages = load_pages(ch, folder)
            upath = os.path.join(folder, "usage.json")
            usage = json.load(open(upath, encoding="utf-8")) if os.path.exists(upath) else {"muse": [], "jev": []}
            for name, fn in (("muse", run_muse), ("jev", run_jev)):
                path = os.path.join(folder, f"{name}.json")
                if os.path.exists(path) and name not in rerun:
                    continue
                print(f"   running {name}...")
                result, usage[name] = fn(pages)
                json.dump(result, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            json.dump(usage, open(upath, "w", encoding="utf-8"), indent=1)
            json.dump({"id": ch["id"], "name": ch["name"], "run_at": time.strftime("%Y-%m-%d %H:%M"),
                       "muse_model": MUSE_MODEL, "jev_model": JEV_MODEL},
                      open(os.path.join(folder, "meta.json"), "w", encoding="utf-8"), indent=1)
            for name, price in (("muse", MUSE_PRICE), ("jev", JEV_PRICE)):
                c = cost(usage[name], price)
                print(f"   {name}: {c['calls']} calls, {c['input_tokens']:,} in, {c['output_tokens']:,} out, ${c['usd']:.5f}")
    build_report()


if __name__ == "__main__":
    main()
