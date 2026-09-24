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
Converted items contain newly written distractors/wording, so they are queued
for (grouped, compact) Gemini verification; deterministic conversions are not.
"""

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
  question_data = {"correct_answer":"model answer in words, <= 60 words"}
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
3. "long_answer" (derivations, multi-part explanations, several concepts): split into 2-4 atomic items. Use "theory" for
   single concepts (each answerable in <= 60 words), "tof" for key facts, "mtf" for quantity<->expression/unit/graph
   relations, and "mcq" for the final derived result. Together they must cover the official answer.
If a question has a Figure, the SAME figure image is attached to every item you create, so items may say
"in the figure shown"; keep the figure's labels/values consistent with it.
Every correct answer MUST follow from the official answer/solution; do not add facts beyond NCERT. All maths in LaTeX $...$.
Each item also needs: "explanation": {"summary":..,"steps":[{"title":..,"text":..}],"common_mistake":..},
"s": subtopic key, "difficulty": 1-5 (1 recall .. 3 NEET .. 4 JEE Main .. 5 JEE Advanced), "keywords": 2-5 snake_case concepts.
Return ONLY JSON: [{"id":"X1","category":"numerical|conceptual_short|long_answer","items":[{"question_type":..,"question_text":..,"question_data":{..},"explanation":{..},"s":"S3","difficulty":3,"keywords":[..]}]}]"""


def build_conversion_prompt(batch: List[Dict[str, Any]], catalog: List[Dict[str, Any]], chapter_name: str) -> str:
    blocks = []
    for i, q in enumerate(batch, 1):
        blocks.append(
            f"X{i} [{q.get('exemplar_section') or 'subjective'}] {q['question_text'][:1200]}"
            + (f"\nFigure: {q['figure_description']}" if q.get("figure_description") else "")
            + f"\nOfficial answer: {q.get('official_answer') or ''}"
            + (f"\nOfficial solution: {q['official_solution'][:1500]}" if q.get("official_solution") else "")
        )
    subtopics = format_catalog_for_prompt(catalog) if catalog else '(no taxonomy: use "")'
    return f"Chapter: {chapter_name}\n\nSUBTOPICS:\n{subtopics}\n\nQUESTIONS:\n" + "\n\n".join(blocks)


def _clean_str_list(values: Any) -> List[str]:
    return [str(v).strip() for v in values or [] if str(v).strip()]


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
        question_data = {
            "left_column": raw.get("left_column") or [],
            "right_column": raw.get("right_column") or [],
            "correct_pairs": raw.get("correct_pairs") or [],
            "options": _clean_str_list(raw.get("options")),
            "correct_answer": str(raw.get("correct_answer") or "").strip(),
        }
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
        "import_notes": [],
        "needs_verification": True,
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
        get_meta_client, DEFAULT_GENERATION_MODEL, FALLBACK_GENERATION_MODEL, clean_json_text,
    )
    from backend.services.token_logger import log_token_usage

    results: Dict[int, List[Dict[str, Any]]] = {}
    targets = [i for i, q in enumerate(questions) if q.get("official_answer") or q.get("official_solution")]
    if not targets:
        return results
    client = get_meta_client(api_key)
    model = model_name or DEFAULT_GENERATION_MODEL
    batches = [targets[i:i + CONVERT_BATCH_SIZE] for i in range(0, len(targets), CONVERT_BATCH_SIZE)]

    for b, idxs in enumerate(batches, 1):
        if progress:
            progress({"message": f"Converting numericals / long answers into app question types ({b}/{len(batches)})..."})
        batch = [questions[i] for i in idxs]
        messages = [
            {"role": "system", "content": CONVERSION_RULES},
            {"role": "user", "content": build_conversion_prompt(batch, catalog, chapter_name)},
        ]
        try:
            try:
                resp = client.chat.completions.create(model=model, messages=messages, temperature=0.3)
                used = model
            except Exception:
                resp = client.chat.completions.create(model=FALLBACK_GENERATION_MODEL, messages=messages, temperature=0.3)
                used = FALLBACK_GENERATION_MODEL
            log_token_usage(action=f"Exemplar Conversion ({chapter_name})", model_name=used,
                            items_count=len(batch), response_obj=resp)
            parsed = json_repair.repair_json(clean_json_text(resp.choices[0].message.content or ""), return_objects=True)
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
    return results
