"""
Deterministic, zero-token quality gate for staged questions.

Runs before any question is sent to the Gemini verifier:
  * ``repair_question`` fixes mechanical problems locally (letter answers,
    True/False casing, unicode math -> LaTeX, answer text that differs from
    its option only by whitespace);
  * ``lint_question`` reports structural defects that no amount of solving
    can pass (missing options, answer not among options, broken MTF pairs,
    unbalanced ``$`` delimiters, empty explanation...).

Questions with lint issues are marked failed immediately with actionable
remarks and routed to the (cheap) auto-fix path, so paid verification
tokens are only spent on questions that are structurally sound.
"""

import copy
import re
from typing import Any, Dict, List, Tuple

UNICODE_MATH_CHARS = set("μθΩσπΔαβλ°×÷√²³⁻¹₁₂≈≠≤≥")
LETTERS = "ABCDEFGH"


def _inner(q: Dict[str, Any]) -> Dict[str, Any]:
    inner = q.get("question_data")
    if not isinstance(inner, dict):
        inner = {}
        q["question_data"] = inner
    return inner


def _squash(text: Any) -> str:
    return re.sub(r"\s+", "", str(text or "")).lower()


def _iter_strings(val: Any):
    if isinstance(val, str):
        yield val
    elif isinstance(val, list):
        for v in val:
            yield from _iter_strings(v)
    elif isinstance(val, dict):
        for v in val.values():
            yield from _iter_strings(v)


def _unbalanced_dollars(text: str) -> bool:
    cleaned = text.replace("\\$", "").replace("$$", "")
    return cleaned.count("$") % 2 == 1


_CONTROL = re.compile(r"[\x01-\x09\x0b\x0c\x0e-\x1f]")


def markup_issues(text: Any, single_line: bool = False) -> List[str]:
    """Markup that corrupts what a student sees, never style. Mirrors SQL public.markup_issues
    (SadhanaPath migration 20261019090000), which re-checks every published row.

    A tab, backspace or form feed inside text is JSON-escape corruption of \\text, \\beta/\\bar, \\frac."""
    t = str(text or "")
    out: List[str] = []
    if _CONTROL.search(t):
        out.append("control_character")
    if single_line and re.search(r"[\r\n]", t):
        out.append("line_break_in_option")
    if re.search(r"(?<!\\)\\\\[a-zA-Z]{2,}", t):
        out.append("double_escaped_latex")   # \\frac from an extra escaping pass renders as text
    s = re.sub(r"\\[{}$]", "", t.replace("\\\\", ""))
    depth = 0
    for c in re.sub(r"[^{}]", "", s):
        depth += 1 if c == "{" else -1
        if depth < 0:
            break
    if depth != 0:
        out.append("unbalanced_braces")
    if s.count("$") % 2:
        out.append("unbalanced_dollar")
    if s.count("\\(") != s.count("\\)") or s.count("\\[") != s.count("\\]"):
        out.append("unbalanced_math_delimiters")
    if len(re.findall(r"\\left(?![a-zA-Z])", s)) != len(re.findall(r"\\right(?![a-zA-Z])", s)):
        out.append("unbalanced_left_right")
    return out


_LABEL_PREFIX = re.compile(r"^\s*\(?[A-Da-d1-4]\)\s")


def _mcq_option_texts(q: Dict[str, Any]) -> List[str]:
    inner = _inner(q)
    opts = inner.get("options")
    if not opts:
        opts = [o.get("text", "") if isinstance(o, dict) else o for o in (q.get("options") or [])]
    return [str(o.get("text", "") if isinstance(o, dict) else o) for o in opts or []]


def _letter_to_text(answer: str, options: List[str]) -> str:
    a = str(answer or "").strip().strip("()").strip().upper()
    if len(a) == 1 and a in LETTERS and LETTERS.index(a) < len(options):
        return options[LETTERS.index(a)]
    return str(answer or "")


def repair_question(q: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str]]:
    """Returns (repaired_copy, list_of_changes). Never raises."""
    q = copy.deepcopy(q or {})
    changes: List[str] = []
    try:
        q_type = str(q.get("question_type") or "mcq").lower()
        inner = _inner(q)

        if any(ch in UNICODE_MATH_CHARS for s in _iter_strings([q.get("question_text"), inner, q.get("explanation")]) for ch in s):
            from backend.services.verification_batch_service import normalize_latex
            q["question_text"] = normalize_latex(q.get("question_text"))
            q["question_data"] = inner = normalize_latex(inner)
            if q.get("explanation") is not None:
                q["explanation"] = normalize_latex(q.get("explanation"))
            changes.append("converted unicode math symbols to LaTeX")

        if q_type in ("mcq", "mcq_multi"):
            options = _mcq_option_texts(q)
            stripped = [o.strip() for o in options]
            if stripped != options:
                options = stripped
                changes.append("trimmed option whitespace")
            inner["options"] = options
            q["options"] = [{"label": LETTERS[i], "text": t} for i, t in enumerate(options) if i < len(LETTERS)]

            if q_type == "mcq":
                ans = inner.get("correct_answer") or q.get("correct_answer") or q.get("answer_key") or ""
                resolved = _letter_to_text(ans, options)
                if resolved not in options:
                    for opt in options:
                        if _squash(opt) and _squash(opt) == _squash(resolved):
                            resolved = opt
                            break
                if resolved != inner.get("correct_answer"):
                    inner["correct_answer"] = resolved
                    changes.append("normalized correct_answer to exact option text")
                if resolved in options:
                    letter = LETTERS[options.index(resolved)]
                    q["correct_answer"] = q["answer_key"] = letter
            else:
                answers = inner.get("correct_answers") or []
                if isinstance(answers, str):
                    answers = [a.strip() for a in re.split(r"[,;]", answers) if a.strip()]
                fixed = [_letter_to_text(a, options) for a in answers]
                if fixed != inner.get("correct_answers"):
                    inner["correct_answers"] = fixed
                    changes.append("normalized correct_answers to option text")
                inner["correct_answer"] = ", ".join(fixed)

        elif q_type == "tof":
            ans = str(inner.get("correct_answer") or q.get("correct_answer") or "").strip().lower()
            mapped = {"true": "True", "t": "True", "false": "False", "f": "False"}.get(ans)
            if mapped and mapped != inner.get("correct_answer"):
                inner["correct_answer"] = mapped
                changes.append("normalized True/False answer")
            if mapped:
                q["correct_answer"] = q["answer_key"] = mapped
    except Exception as e:  # repair is best-effort
        changes.append(f"repair skipped: {e}")
    return q, changes


def lint_question(q: Dict[str, Any]) -> List[str]:
    """Returns a list of blocking issues (empty list = structurally sound)."""
    issues: List[str] = []
    q = q or {}
    q_type = str(q.get("question_type") or "mcq").lower()
    inner = q.get("question_data") if isinstance(q.get("question_data"), dict) else {}
    stem = str(q.get("question_text") or "").strip()

    if len(stem) < 8:
        issues.append("[AMBIGUOUS_STEM] question_text is empty or too short.")

    if q_type in ("mcq", "mcq_multi"):
        options = _mcq_option_texts(q)
        if len(options) < 4:
            issues.append(f"[STRUCTURE] MCQ needs 4 options, found {len(options)}.")
        if any(not o.strip() for o in options):
            issues.append("[STRUCTURE] One or more options are empty.")
        squashed = [_squash(o) for o in options if o.strip()]
        if len(set(squashed)) != len(squashed):
            issues.append("[POOR_DISTRACTOR] Two or more options are identical.")
        if q_type == "mcq":
            if str(inner.get("correct_answer") or "") not in options:
                issues.append("[ANSWER_MISMATCH] correct_answer does not exactly match any option.")
        else:
            answers = inner.get("correct_answers") or []
            if not answers or any(a not in options for a in answers):
                issues.append("[ANSWER_MISMATCH] correct_answers must be a non-empty subset of the options.")
    elif q_type == "tof":
        if inner.get("correct_answer") not in ("True", "False"):
            issues.append("[STRUCTURE] True/False answer must be exactly 'True' or 'False'.")
    elif q_type == "mtf":
        left = inner.get("left_column") or []
        right = inner.get("right_column") or []
        pairs = inner.get("correct_pairs") or []
        if len(left) < 2 or len(right) < 2:
            issues.append("[STRUCTURE] MTF needs at least 2 items in each column.")
        left_ids = {str(i.get("id")) for i in left if isinstance(i, dict)}
        right_ids = {str(i.get("id")) for i in right if isinstance(i, dict)}
        for p in pairs:
            if not isinstance(p, dict) or str(p.get("left_id")) not in left_ids or str(p.get("right_id")) not in right_ids:
                issues.append("[STRUCTURE] correct_pairs reference ids missing from the columns.")
                break
        if not pairs:
            issues.append("[STRUCTURE] MTF has no correct_pairs.")
        opts = inner.get("options") or []
        if opts and inner.get("correct_answer") not in opts:
            issues.append("[ANSWER_MISMATCH] MTF correct_answer is not one of its options.")
    elif q_type == "fib":
        blanks = inner.get("blanks") or []
        if not blanks or any(not isinstance(b, dict) or not str(b.get("correct") or "").strip() for b in blanks):
            issues.append("[STRUCTURE] Fill-in item needs every blank to have a correct answer.")
        for b in blanks:
            if isinstance(b, dict) and f"[{b.get('id')}]" not in stem:
                issues.append(f"[STRUCTURE] Blank [{b.get('id')}] is missing from the question text.")
                break
    else:
        if len(str(inner.get("correct_answer") or "").strip()) < 3:
            issues.append("[STRUCTURE] Subjective question has no model answer.")
        if re.search(r"\b(?:derive|prove|show\s+that|deduce)\b", stem, re.IGNORECASE):
            issues.append("[STRUCTURE] Theory questions are answered in text/speech: ask about the concept, not a derivation or proof.")

    # Notation style is never checked (the app normalises it), but corrupted markup is: it shows
    # the student a different expression from the one that was verified.
    where = [("question", stem, False)]
    if q_type in ("mcq", "mcq_multi"):
        where += [(f"option {i + 1}", o, True) for i, o in enumerate(_mcq_option_texts(q))]
        if any(_LABEL_PREFIX.match(o) for o in _mcq_option_texts(q)):
            issues.append("[STRUCTURE] Option text starts with a label such as '(A)'; labels are added by the app and go wrong when options are shuffled.")
    elif q_type == "fib":
        where += [(f"blank {b.get('id')}", b.get("correct"), True) for b in inner.get("blanks") or [] if isinstance(b, dict)]
    for name, text, single in where:
        for problem in markup_issues(text, single):
            issues.append(f"[MARKUP] {problem.replace('_', ' ')} in {name}.")

    # Numerical key check against the setter's own calculation (design.calc) -- free and exact.
    from backend.services.numeric_check import check_item
    issues.extend(f"[WRONG_ANSWER] {i}." for i in check_item(q))

    expl = q.get("explanation")
    if isinstance(expl, dict):
        has_body = bool(str(expl.get("summary") or "").strip()) or any(
            str((s or {}).get("text") if isinstance(s, dict) else s).strip() for s in expl.get("steps") or []
        )
    else:
        has_body = bool(str(expl or "").strip())
    if not has_body:
        issues.append("[EXPLANATION] Explanation is empty.")

    return issues


def apply_review_edit(q: Dict[str, Any]) -> None:
    """The review form edits the labelled top-level options and a letter or text key, but
    publishing reads question_data.options / correct_answer. Copies the edit inward so the two
    copies can never disagree. Raises ValueError when the key is not exactly one option."""
    q_type = str(q.get("question_type") or "mcq").lower()
    inner = _inner(q)
    if q_type == "mcq":
        raw = q.get("options")
        options = [str(o.get("text", "") if isinstance(o, dict) else o).strip() for o in raw] if raw else _mcq_option_texts(q)
        key = _letter_to_text(q.get("answer_key") or q.get("correct_answer") or "", options)
        hits = [o for o in options if " ".join(o.split()) == " ".join(str(key).split())]
        if len(hits) != 1:
            raise ValueError("The answer key must name exactly one option.")
        inner["options"] = options
        inner["correct_answer"] = hits[0]
        q["options"] = [{"label": LETTERS[i], "text": t} for i, t in enumerate(options) if i < len(LETTERS)]
        q["correct_answer"] = q["answer_key"] = LETTERS[options.index(hits[0])]
    elif q_type == "tof":
        mapped = {"true": "True", "t": "True", "false": "False", "f": "False"}.get(
            str(q.get("answer_key") or q.get("correct_answer") or "").strip().lower())
        if not mapped:
            raise ValueError("A true/false answer must be True or False.")
        inner["correct_answer"] = q["correct_answer"] = q["answer_key"] = mapped


def prepare_for_verification(q: Dict[str, Any]) -> Tuple[Dict[str, Any], List[str], List[str]]:
    """repair -> lint. Returns (repaired_question, changes, blocking_issues)."""
    repaired, changes = repair_question(q)
    return repaired, changes, lint_question(repaired)
