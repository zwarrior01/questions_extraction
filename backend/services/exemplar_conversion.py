"""
Converts NCERT Exemplar items into the four question types the app can serve
(mcq, theory, tof, mtf).

Why: exemplar books contain MCQ-II (one-or-more correct), numericals and long
answers. The app answers 'theory' by typed/spoken text, so a numerical or a
multi-part derivation cannot be served as 'theory', and there is no
multiple-correct type.

Rules (the official answer is always the ground truth):
  * MCQ-II      -> single-correct MCQ in NEET statement format
                   ("(i) and (iii) only"); deterministic, no LLM.
  * conceptual  -> theory with a concise, speakable model answer.
  * numerical   -> one self-contained MCQ per computed quantity/sub-part:
                   official value + 3 distractors built from specific mistakes.
  * long answer -> 2-4 atomic items (theory for one concept each, tof facts,
                   mtf relations, mcq on the final result).
The official answer is ground truth, so there is NO LLM verification: converted items must pass free
local checks (structure, independence, speakable theory answers, numeric key vs official value); anything
failing them, or built without an official answer (textbook-derived), is parked for a human.
"""

import json
import re
from itertools import combinations
from typing import Any, Callable, Dict, List, Optional

from backend.services.taxonomy_resolver import (
    format_catalog_for_prompt, resolve_subtopic_id, lexical_classify, question_text_for_matching,
)

ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii"]
LETTERS = "ABCDEFGH"
CONVERT_BATCH_SIZE = 4
SECTION_BY_TYPE = {"theory": ("Section A", 0), "mcq": ("Section B", 1), "tof": ("Section C", 2), "mtf": ("Section C", 2)}

ProgressFn = Optional[Callable[[Dict[str, Any]], None]]


# ---------------------------------------------------------------------------
# MCQ-II -> single-correct statement-combination MCQ (deterministic)
# ---------------------------------------------------------------------------

def _combo_label(indices) -> str:
    names = [f"({ROMAN[i]})" for i in sorted(indices)]
    if len(names) == 1:
        return f"{names[0]} only"
    return ", ".join(names[:-1]) + f" and {names[-1]}" + (" only" if len(names) < 4 else "")


def combination_options(n: int, correct: List[int], k: int = 4) -> List[str]:
    """Correct combination + the (k-1) closest wrong combinations, in a stable order."""
    correct_set = frozenset(correct)
    candidates = [frozenset(c) for r in range(1, n + 1) for c in combinations(range(n), r)]
    wrong = [c for c in candidates if c != correct_set]
    wrong.sort(key=lambda c: (len(c ^ correct_set), abs(len(c) - len(correct_set)), sorted(c)))
    chosen = [correct_set] + wrong[:k - 1]
    chosen.sort(key=lambda c: (len(c), sorted(c)))
    return [_combo_label(c) for c in chosen]


def convert_multi_correct(q: Dict[str, Any]) -> Dict[str, Any]:
    """mcq_multi staged question -> single-correct mcq. Returns the question unchanged if not convertible."""
    inner = q.get("question_data") or {}
    statements = [str(s) for s in inner.get("options") or []]
    correct_texts = inner.get("correct_answers") or []
    correct = [statements.index(t) for t in correct_texts if t in statements]
    if len(statements) < 2 or not correct or len(statements) > len(ROMAN):
        return q
    options = combination_options(len(statements), correct)
    answer = _combo_label(correct)
    stem = (q.get("question_text", "").rstrip()
            + "\n\n" + "\n".join(f"({ROMAN[i]}) {s}" for i, s in enumerate(statements))
            + "\n\nChoose the correct option.")
    letter = LETTERS[options.index(answer)]
    return {
        **q,
        "question_type": "mcq",
        "question_text": stem,
        "question_data": {"options": options, "correct_answer": answer},
        "options": [{"label": LETTERS[i], "text": t} for i, t in enumerate(options)],
        "correct_answer": letter,
        "answer_key": letter,
        "original_format": "mcq_multi",
        "official_answer_raw": q.get("official_answer"),
        "official_answer": answer,
        "conversion": "multi_correct_to_statement_mcq",
    }


# ---------------------------------------------------------------------------
# Subjective -> mcq / theory / tof / mtf (LLM, grounded on the official answer)
# ---------------------------------------------------------------------------

CONVERSION_RULES = """You convert official NCERT Exemplar SUBJECTIVE questions into items for an app that supports ONLY these types:
- "mcq": single correct, exactly 4 options. question_data = {"options":[4 strings],"correct_answer":"<exact text of the correct option>"}
- "theory": answered by typing or SPEAKING a short answer. NEVER calculations, formula substitution or derivations.
  question_data = {"correct_answer":"model answer in plain words, <= 60 words, NO LaTeX/$ and no formulas"}
- "tof": question_text is ONE factual statement. question_data = {"correct_answer":"True"|"False"}
- "mtf": question_data = {"left_column":[{"id":"1","text":..}..], "right_column":[{"id":"A","text":..}..],
  "correct_pairs":[{"left_id":"1","right_id":"A"}..], "options":[4 code strings like "1-A, 2-B, 3-C, 4-D"], "correct_answer":"<one of options>"}

Classify each question (category) and convert:
1. "numerical" (any calculation): create ONE self-contained "mcq" per computed quantity / sub-part. Copy every given value
   into each stem (restate results of earlier parts if needed). The correct option is the OFFICIAL final value
   (same units). The 3 distractors must come from specific, realistic mistakes (wrong formula, missed factor of 2,
   unit slip, sign error) and must all be different from the correct value. Never "theory" for numericals.
   When a numerical asks for 3-4 related quantities, you MAY instead create one "mtf" matching each quantity to its
   official value (plus mcq items for the hardest parts).
2. "conceptual_short" (answerable in 2-3 spoken sentences): ONE "theory" item; the model answer is the official answer, condensed.
   "theory" and "tof" items must test ONE concept and be easy to answer in text; never put calculations in them.
3. "long_answer" (multi-part explanations, several concepts): split into 2-4 atomic items. Use "theory" for
   single concepts (each answerable in <= 60 words), "tof" for key facts, "mtf" for quantity<->expression/unit/graph
   relations, and "mcq" for the final result. Together they must cover the official answer.
4. "derivation" (prove that / derive / show that / deduce / obtain an expression / theorem): NEVER ask the student to
   derive or prove anything. Test the concepts behind it instead:
   - 1-2 "theory" items on the underlying idea (the principle used, an assumption and why it is needed, the physical
     meaning of the result or of a term in it, when it holds);
   - one "mcq" whose correct option is the final derived result/expression (distractors = typical wrong forms);
   - optionally an "mtf" matching quantities/steps to their expressions, or a "tof" on a key step.

DISTRACTORS (NEET/JEE standard, mandatory for every mcq):
- All 4 options are from the SAME domain and of similar length and detail; the correct option must NOT be the
  longest or the only detailed one.
- Each wrong option is a specific misconception a real student holds (a neighbouring stage/category, a confused
  term, a reversed relation, a partially correct statement). Never absurd options (unrelated lab equipment,
  "without studying", "only habitat") that can be ruled out without knowing the topic.
- No "all of the above"/"none of the above". Do not reveal the answer in the stem.
- Options are re-ordered by code afterwards: the explanation must name options by content, never by letter or
  position ("option A", "the first option").

INDEPENDENCE (mandatory): every item must be COMPLETE and SELF-CONTAINED, readable on its own in any order.
Restate the full situation and every given value in each item. NEVER write "the same ball", "the above question",
"the previous part", "part (a)", "question 3.2", "as before", "the original question" or similar references.
(Referring to "the figure shown" is allowed when the question has a figure.)
If a question has a Figure, the SAME figure image is attached to every item you create, so items may say
"in the figure shown"; keep the figure's labels/values consistent with it.
Every correct answer MUST follow from the official answer/solution; do not add facts beyond NCERT. All maths in LaTeX $...$
(except theory model answers, which are plain words). If the official answer is missing, derive it ONLY from the
"Textbook excerpt" given with the question.
Match-the-following column texts must NOT carry their own labels like "(a)" or "(i)".
Each item also needs: "explanation": {"summary":..,"steps":[{"title":..,"text":..}],"common_mistake":..},
"s": subtopic key, "difficulty": 1-5 (1 recall .. 3 NEET .. 4 JEE Main .. 5 JEE Advanced), "keywords": 2-5 snake_case concepts.
Return ONLY JSON: [{"id":"X1","category":"numerical|conceptual_short|long_answer|derivation","items":[{"question_type":..,"question_text":..,"question_data":{..},"explanation":{..},"s":"S3","difficulty":3,"keywords":[..]}]}]"""


def build_conversion_prompt(batch: List[Dict[str, Any]], catalog: List[Dict[str, Any]], chapter_name: str) -> str:
    blocks = []
    for i, q in enumerate(batch, 1):
        blocks.append(
            f"X{i} [{q.get('exemplar_section') or 'subjective'}] {q['question_text'][:1200]}"
            + (f"\nFigure: {q['figure_description']}" if q.get("figure_description") else "")
            + f"\nOfficial answer: {q.get('official_answer') or '(missing: derive from the textbook excerpt)'}"
            + (f"\nOfficial solution: {q['official_solution'][:1500]}" if q.get("official_solution") else "")
            + (f"\nTextbook excerpt: {q['_textbook'][:1200]}" if q.get("_textbook") else "")
        )
    subtopics = format_catalog_for_prompt(catalog) if catalog else '(no taxonomy: use "")'
    return f"Chapter: {chapter_name}\n\nSUBTOPICS:\n{subtopics}\n\nQUESTIONS:\n" + "\n\n".join(blocks)


def _clean_str_list(values: Any) -> List[str]:
    return [str(v).strip() for v in values or [] if str(v).strip()]


CROSS_REFERENCE_RE = re.compile(
    r"\b(?:same|above|previous|preceding|earlier|former|latter|said|aforementioned)\s+"
    r"(?:ball|body|bodies|particle|object|question|part|case|situation|problem|block|car|projectile|system|"
    r"stone|body|motion|train|boat|man|person|vehicle|rod|wire|values?|data|setup|scenario)\b"
    r"|\bpart\s*\(\s*[a-e]\s*\)|\bpart\s+[a-e]\b|\bresult\s+of\s+(?:the\s+)?(?:previous|above|earlier)\b|\b(?:question|q\.?)\s*\d+(?:\.\d+)*\b"
    r"|\bas\s+(?:above|before|in\s+the\s+previous)\b|\boriginal\s+question\b|\bin\s+the\s+above\b"
    r"|\b(?:for|in|on|from|of)\s+the\s+same\s+(?!time|speed|velocity|direction|magnitude|height|rate|amount|value|level|way)\w+",
    re.IGNORECASE,
)
DERIVATION_RE = re.compile(
    r"\b(?:derive|derivation|prove|proof|show\s+that|deduce|obtain\s+(?:an?\s+)?(?:expression|relation|formula))\b",
    re.IGNORECASE,
)


LABEL_RE = re.compile(r"^\s*\((?:[a-h]|[ivx]{1,4}|\d)\)\s*", re.IGNORECASE)
NUM_RE = re.compile(r"-?\d+(?:\.\d+)?")


def item_problems(q_type: str, stem: str, answer: str = "") -> List[str]:
    """Deterministic checks for converted items (independence, no derivation, speakable theory answers)."""
    problems = []
    if CROSS_REFERENCE_RE.search(stem or ""):
        problems.append("refers to another question/part; restate the full situation and all given values")
    if q_type in ("theory", "tof") and DERIVATION_RE.search(stem or ""):
        problems.append("asks for a derivation/proof; test the underlying concept instead")
    if q_type == "theory" and ("$" in answer or "\\" in answer or len(answer.split()) > 60):
        problems.append("theory model answer must be plain words (<= 60 words, no formulas/LaTeX) so it can be spoken")
    return problems


def option_length_problem(options: List[str], answer: str) -> Optional[str]:
    """Test-wise students pick the longest, most detailed option; flag a key that stands out by length."""
    others = [len(o) for o in options if o != answer]
    if not others or len(answer) < 40:
        return None
    if len(answer) > 1.6 * (sum(others) / len(others)) and len(answer) > max(others) + 15:
        return "correct option is much longer/more detailed than the distractors; make all four similar in length and detail"
    return None


def shuffle_mtf(question_data: Dict[str, Any], seed: str) -> Dict[str, Any]:
    """Re-letters the right column in a seeded random order so the key is never 1-A, 2-B, 3-C, 4-D."""
    import random
    right = question_data.get("right_column") or []
    ids = [str(r.get("id")) for r in right if isinstance(r, dict)]
    if len(ids) < 2 or len(ids) != len(right):
        return question_data
    rng = random.Random(seed)
    for _ in range(20):
        perm = ids[:]
        rng.shuffle(perm)
        if all(a != b for a, b in zip(ids, perm)):
            break
    rename = dict(zip(ids, perm))  # old id -> new id
    new_right = sorted(({**r, "id": rename[str(r["id"])]} for r in right), key=lambda r: r["id"])
    pairs = [{**pr, "right_id": rename.get(str(pr.get("right_id")), pr.get("right_id"))}
             for pr in question_data.get("correct_pairs") or [] if isinstance(pr, dict)]

    def recode(code: str) -> str:
        return re.sub(r"(\d+)\s*-\s*([A-Za-z])", lambda m: f"{m.group(1)}-{rename.get(m.group(2), m.group(2))}", code)

    options = [recode(o) for o in question_data.get("options") or []]
    return {**question_data, "right_column": new_right, "correct_pairs": pairs, "options": options,
            "correct_answer": recode(question_data.get("correct_answer") or "")}


def numeric_key_note(key_text: str, official: str) -> Optional[str]:
    """Free check: a numeric MCQ key should match a number in the short official answer (any power-of-10 unit shift)."""
    from backend.services.numeric_check import number_from_text
    official = str(official or "")
    if not official or len(official) > 120:
        return None
    key = number_from_text(key_text)
    nums = [float(x) for x in NUM_RE.findall(official.replace(",", ""))]
    if key is None or not nums or key == 0:
        return None
    for n in nums:
        for scale in (1, 1e3, 1e-3, 1e2, 1e-2, 1e6, 1e-6):
            if n and abs(key * scale - n) <= 0.03 * abs(n):
                return None
    return f"Check: keyed value {key:g} does not match the official answer '{official[:60]}'."


def normalize_converted_item(item: Dict[str, Any], parent: Dict[str, Any], index: int,
                             catalog: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Validates one LLM item and builds a staged question from it; None if unusable."""
    q_type = str(item.get("question_type") or "").lower().strip()
    stem = str(item.get("question_text") or "").strip()
    raw = item.get("question_data") if isinstance(item.get("question_data"), dict) else {}
    if q_type not in SECTION_BY_TYPE or len(stem) < 8:
        return None

    options_ui: List[Dict[str, str]] = []
    if q_type == "mcq":
        options = _clean_str_list(raw.get("options"))[:4]
        answer = str(raw.get("correct_answer") or "").strip()
        m = re.fullmatch(r"\(?([A-Da-d])\)?", answer)
        if m and len(options) == 4:
            answer = options[LETTERS.index(m.group(1).upper())]
        if len(options) != 4 or answer not in options:
            return None
        question_data = {"options": options, "correct_answer": answer}
        options_ui = [{"label": LETTERS[i], "text": t} for i, t in enumerate(options)]
        key = LETTERS[options.index(answer)]
    elif q_type == "tof":
        answer = {"true": "True", "false": "False"}.get(str(raw.get("correct_answer")).strip().lower())
        if not answer:
            return None
        question_data, key = {"correct_answer": answer}, answer
    elif q_type == "mtf":
        def _strip(col):
            return [{**c, "text": LABEL_RE.sub("", str(c.get("text") or ""))} if isinstance(c, dict) else c for c in col or []]
        question_data = {
            "left_column": _strip(raw.get("left_column")),
            "right_column": _strip(raw.get("right_column")),
            "correct_pairs": raw.get("correct_pairs") or [],
            "options": _clean_str_list(raw.get("options")),
            "correct_answer": str(raw.get("correct_answer") or "").strip(),
        }
        question_data = shuffle_mtf(question_data, f"{parent.get('question_number')}-{index}-{stem[:40]}")
        key = question_data["correct_answer"]
    else:
        answer = str(raw.get("correct_answer") or "").strip()
        if len(answer) < 3:
            return None
        question_data, key = {"correct_answer": answer}, answer

    expl = item.get("explanation") if isinstance(item.get("explanation"), dict) else {}
    steps = [
        {"step_number": n, "title": str(s.get("title") or f"Step {n}"), "text": str(s.get("text") or "")}
        if isinstance(s, dict) else {"step_number": n, "title": f"Step {n}", "text": str(s)}
        for n, s in enumerate(expl.get("steps") or [], 1)
    ]
    try:
        difficulty = max(1, min(5, int(item.get("difficulty") or 3)))
    except (TypeError, ValueError):
        difficulty = 3

    section_label, section_index = SECTION_BY_TYPE[q_type]
    problems = item_problems(q_type, stem, str(question_data.get("correct_answer") or ""))
    notes: List[str] = []
    if q_type == "mcq":
        length_issue = option_length_problem(question_data["options"], question_data["correct_answer"])
        if length_issue:
            problems.append(length_issue)
        note = numeric_key_note(question_data["correct_answer"], parent.get("official_answer") or "")
        if note:
            notes.append(note)
    derived = not (parent.get("official_answer") or parent.get("official_solution"))
    if derived:
        notes.append("Answer derived from the NCERT textbook (no official key): check it before promoting.")
    converted = {
        **{k: v for k, v in parent.items() if k not in ("question_data", "options", "explanation", "import_notes")},
        "question_number": f"{parent.get('question_number')}-{index}",
        "question_text": stem,
        "question_type": q_type,
        "section_label": section_label,
        "section_index": section_index,
        "question_data": question_data,
        "options": options_ui,
        "correct_answer": key,
        "answer_key": key,
        "explanation": {
            "summary": str(expl.get("summary") or ""),
            "definition": str(expl.get("definition") or ""),
            "steps": steps,
            "common_mistake": str(expl.get("common_mistake") or ""),
        },
        "required_keywords": _clean_str_list(item.get("keywords"))[:6],
        "difficulty_level": difficulty,
        "source_kind": "ncert_exemplar_converted",
        "derived_from": parent.get("question_number"),
        "original_format": parent.get("exemplar_section") or "subjective",
        "import_notes": notes,
        "needs_verification": False,
        "answer_source": "derived_from_textbook" if derived else "official",
        "_problems": problems,
        "_raw_item": item,
    }
    sid = resolve_subtopic_id(item.get("s"), catalog) if catalog else None
    method = "llm_tag" if sid else None
    if catalog and not sid:
        sid = lexical_classify(question_text_for_matching(converted), catalog)
        method = "lexical" if sid else None
    converted["subtopic_id"], converted["subtopic_link"] = sid, method
    converted["secondary_subtopic_ids"] = []
    return converted


def convert_subjective_questions(
    questions: List[Dict[str, Any]],
    catalog: List[Dict[str, Any]],
    chapter_name: str,
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
    progress: ProgressFn = None,
) -> Dict[int, List[Dict[str, Any]]]:
    """
    Returns {index_in_questions: [converted items]} for every question converted successfully.
    Questions missing from the result could not be converted (caller keeps and parks them).
    """
    import json_repair
    from backend.services.llm_generation_service import (
        get_meta_client, clean_json_text,
    )
    from backend.services.model_registry import get_task_model, get_task_fallback
    from backend.services.token_logger import log_token_usage

    results: Dict[int, List[Dict[str, Any]]] = {}
    targets = [i for i, q in enumerate(questions)
               if q.get("official_answer") or q.get("official_solution") or q.get("_textbook")]
    if not targets:
        return results
    client = get_meta_client(api_key)
    model = get_task_model("exemplar_convert", model_name)
    fallback = get_task_fallback("exemplar_convert") or model
    batches = [targets[i:i + CONVERT_BATCH_SIZE] for i in range(0, len(targets), CONVERT_BATCH_SIZE)]

    def call(messages: List[Dict[str, str]], count: int, action: str):
        try:
            resp = client.chat.completions.create(model=model, messages=messages, temperature=0.3)
            used = model
        except Exception:
            resp = client.chat.completions.create(model=fallback, messages=messages, temperature=0.3)
            used = fallback
        log_token_usage(action=f"{action} ({chapter_name})", model_name=used, items_count=count, response_obj=resp)
        return json_repair.repair_json(clean_json_text(resp.choices[0].message.content or ""), return_objects=True)

    for b, idxs in enumerate(batches, 1):
        if progress:
            progress({"message": f"Converting numericals / long answers / derivations into app question types ({b}/{len(batches)})..."})
        batch = [questions[i] for i in idxs]
        try:
            parsed = call([{"role": "system", "content": CONVERSION_RULES},
                           {"role": "user", "content": build_conversion_prompt(batch, catalog, chapter_name)}],
                          len(batch), "Exemplar Conversion")
        except Exception as e:
            print(f"[Exemplar Conversion] Batch {b} failed: {e}")
            continue

        for pos, entry in enumerate(parsed if isinstance(parsed, list) else []):
            if not isinstance(entry, dict):
                continue
            m = re.search(r"(\d+)", str(entry.get("id") or ""))
            local = int(m.group(1)) - 1 if m else pos
            if not 0 <= local < len(idxs):
                continue
            parent = questions[idxs[local]]
            items = [
                normalize_converted_item(it, parent, n, catalog)
                for n, it in enumerate(entry.get("items") or [], 1) if isinstance(it, dict)
            ]
            items = [it for it in items if it]
            for it in items:
                it["conversion"] = f"subjective_{entry.get('category') or 'unknown'}"
            if items:
                results[idxs[local]] = items

    # --- One repair pass for items that reference other parts or ask for derivations ---
    flagged = [(pi, k, it) for pi, its in results.items() for k, it in enumerate(its) if it.get("_problems")]
    if flagged:
        if progress:
            progress({"message": f"Making {len(flagged)} converted item(s) self-contained..."})
        lines = []
        for n, (pi, _k, it) in enumerate(flagged, 1):
            parent = questions[pi]
            lines.append(
                f"R{n} PROBLEMS: {'; '.join(it['_problems'])}\n"
                f"Original question: {parent['question_text'][:1000]}\n"
                f"Official answer: {parent.get('official_answer') or ''}\n"
                f"Item to fix: {json.dumps(it['_raw_item'], ensure_ascii=False)[:2500]}"
            )
        repair_prompt = ("Rewrite each item below so it fixes the listed PROBLEMS while keeping its type, correct answer "
                         "and explanation. Return ONLY JSON: [{\"id\":\"R1\",\"item\":{...same item schema...}}]\n\n"
                         + "\n\n".join(lines))
        fixed_by_n: Dict[int, Dict[str, Any]] = {}
        try:
            parsed = call([{"role": "system", "content": CONVERSION_RULES}, {"role": "user", "content": repair_prompt}],
                          len(flagged), "Exemplar Conversion Repair")
            for pos, entry in enumerate(parsed if isinstance(parsed, list) else []):
                if isinstance(entry, dict) and isinstance(entry.get("item"), dict):
                    m = re.search(r"(\d+)", str(entry.get("id") or ""))
                    fixed_by_n[int(m.group(1)) if m else pos + 1] = entry["item"]
        except Exception as e:
            print(f"[Exemplar Conversion] Repair pass failed: {e}")
        for n, (pi, k, it) in enumerate(flagged, 1):
            repaired = None
            if n in fixed_by_n:
                repaired = normalize_converted_item(fixed_by_n[n], questions[pi], k + 1, catalog)
                if repaired:
                    repaired["conversion"] = it.get("conversion")
            results[pi][k] = repaired if repaired and not repaired["_problems"] else None
        for pi in list(results):
            results[pi] = [it for it in results[pi] if it]
            if not results[pi]:
                del results[pi]

    # Renumber and drop internal fields
    for pi, its in results.items():
        for n, it in enumerate(its, 1):
            it["question_number"] = f"{questions[pi].get('question_number')}-{n}"
            it.pop("_problems", None)
            it.pop("_raw_item", None)
    return results
