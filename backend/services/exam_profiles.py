"""
Exam profiles and the paper blueprint (the "paper designer" in a setting board).

Real boards fix the blueprint before any item is written: how many items of each format and
difficulty. The mixes below come from the NCERT "Design of Question Paper" (easy/average/difficult
15/70/15), the NEET pattern (single-correct, statement and assertion-reason items, mostly 1-2 step
numericals) and JEE Main (Section A single-correct + Section B numerical-value answers).

Style rules for NEET were distilled from a published NEET coaching bank (Aakash, Laws of Motion):
short stems, clean numbers, sign/direction traps, symbolic options, terse NCERT-anchored ideas.

Formats are stored on the app's existing types (the student app accepts mcq/mtf/tof/theory/fib):
  standard, statement_set, assertion_reason, case_based -> mcq ; numerical -> fib ; match -> mtf
"""

import random
from typing import Any, Dict, List, Optional

# difficulty_level -> share of the set
DIFFICULTY_MIX: Dict[str, Dict[int, float]] = {
    "neet": {1: 0.05, 2: 0.15, 3: 0.55, 4: 0.25},
    "jee_main": {2: 0.10, 3: 0.35, 4: 0.45, 5: 0.10},
    "jee_advanced": {3: 0.15, 4: 0.45, 5: 0.40},
    "board": {2: 0.15, 3: 0.70, 4: 0.15},
    "mixed": {2: 0.10, 3: 0.50, 4: 0.35, 5: 0.05},
}

# format -> share of the objective (mcq-family) slots
FORMAT_MIX: Dict[str, Dict[str, float]] = {
    "neet": {"standard": 0.60, "statement_set": 0.15, "assertion_reason": 0.10, "case_based": 0.05, "match": 0.10},
    "jee_main": {"standard": 0.60, "numerical": 0.20, "statement_set": 0.10, "match": 0.05, "assertion_reason": 0.05},
    "jee_advanced": {"standard": 0.45, "numerical": 0.30, "statement_set": 0.15, "match": 0.10},
    "board": {"standard": 0.45, "assertion_reason": 0.15, "case_based": 0.20, "statement_set": 0.10, "match": 0.10},
    "mixed": {"standard": 0.55, "numerical": 0.10, "statement_set": 0.15, "assertion_reason": 0.10, "match": 0.10},
}

MIXED_THEORY, MIXED_TOF = 0.15, 0.10  # share of a "mixed" request kept for the app's theory / tof items

FORMAT_TYPE = {"standard": "mcq", "statement_set": "mcq", "assertion_reason": "mcq", "case_based": "mcq",
               "numerical": "fib", "match": "mtf", "tof": "tof", "theory": "theory"}

ASSERTION_REASON_OPTIONS = [
    "Both A and R are true and R is the correct explanation of A",
    "Both A and R are true but R is NOT the correct explanation of A",
    "A is true but R is false",
    "A is false but R is true",
]

EXAM_PROFILES_BLOCK = """
EXAM PROFILES (follow the one named as Target Exam in the request):
neet  - the NEET-UG paper. Stems 1-3 lines (<= 45 words). Numbers are chosen so the answer is clean
        (integers, simple fractions or surds like 15/sqrt(2); g = 10 m s^-2 unless stated). One idea
        applied one step deeper than the textbook; about a minute to solve. Options are short and
        parallel: numbers with units, signed values (-2000 N vs 2000 N), directions (up vs down),
        symbolic forms (sqrt(g/mu r)). Traps: sign/direction slip, a missing factor of 2, the wrong
        mass in F = ma, sin/cos swap, a textbook misconception. Direct NCERT-statement items are
        allowed at difficulty 1-2 but must test an exact NCERT idea, never trivia (no "who said",
        no dates, no names of scientists).
jee_main - JEE Main. Two to four steps across two ideas of the chapter; about two minutes. Data in
        symbols, ratios, graphs described in words, vectors in i, j, k; calculus where natural
        (area under F-t, dv/dt). Symbolic options are common. Numerical-value items (format
        "numerical") have an integer or a 2-decimal answer, no options.
jee_advanced - non-routine, three or more steps, special/limiting cases; "one or more correct" ideas are
        written as statement_set items (the app has single-correct MCQs only).
board   - CBSE: NCERT language, laws and direct application; assertion-reason and case-based.
mixed   - blend of neet and jee_main.
"""

FORMATS_BLOCK = """
FORMATS (set "format" on every item; the slot plan in the request says which to write):
standard         - question_type "mcq": one correct of 4 options.
statement_set    - question_type "mcq": 3-4 statements labelled I, II, III (IV); options are sets such as
                   "I and III only". Exactly one set is right; each wrong set hinges on one statement.
assertion_reason - question_type "mcq": question_text is "Assertion (A): ...\\nReason (R): ..."; options are the
                   4 standard A-R options in the standard order (both true + R explains A | both true, R does
                   not explain A | A true, R false | A false, R true); the app rewrites their wording.
                   Vary which one is correct; R must be a real physics statement, never a restatement of A.
case_based       - ONE object with question_type "case": {"format": "case_based", "passage": "<4-6 line
                   situation with data>", "questions": [3 standard mcq objects that each need the passage]}.
                   Each sub-question is complete with its own design, options, key and explanation.
numerical        - question_type "fib" (JEE Main Section B): the stem ends with "... is [1] <unit>." and
                   question_data = {"blanks": [{"id": "1", "correct": "<number>", "unit": "<unit>",
                   "tolerance": <absolute tolerance>, "hint": "<one-line nudge>",
                   "word_bank": ["<correct>", "<3 values produced by real mistakes>"]}]}.
                   The answer is an integer or has at most 2 decimals.
match            - question_type "mtf" (see question_data BY TYPE).
"""


def _largest_remainder(total: int, shares: Dict[Any, float]) -> Dict[Any, int]:
    raw = {k: total * v for k, v in shares.items()}
    counts = {k: int(x) for k, x in raw.items()}
    left = total - sum(counts.values())
    for k in sorted(raw, key=lambda k: raw[k] - counts[k], reverse=True)[:left]:
        counts[k] += 1
    return counts


def exam_key(exam_target: Optional[str]) -> str:
    k = str(exam_target or "mixed").strip().lower().replace("-", "_").replace(" ", "_")
    return {"jee": "jee_main", "jeemain": "jee_main", "cbse": "board", "boards": "board"}.get(k, k if k in DIFFICULTY_MIX else "mixed")


def plan_slots(num_questions: int, exam_target: Optional[str], question_type: str = "mixed",
               difficulty_level: Optional[int] = None) -> List[Dict[str, Any]]:
    """
    Slot plan for one request: [{"format", "question_type", "difficulty_level"}, ...].
    A fixed difficulty_level (1-5) pins every slot; question_type other than mixed/mcq pins the format.
    Difficulties are interleaved with formats so hard items are not all one format.
    """
    n = max(1, int(num_questions or 1))
    exam = exam_key(exam_target)
    qt = str(question_type or "mixed").lower()

    if qt in ("mixed", "mcq", ""):
        mix = dict(FORMAT_MIX[exam])
        if qt == "mcq":  # mcq family only (no fib / mtf)
            mix = {f: s for f, s in mix.items() if FORMAT_TYPE[f] == "mcq"}
        mix = {f: s / sum(mix.values()) for f, s in mix.items()}
        if qt in ("mixed", ""):  # the app's spoken-theory and true/false practice items
            mix = {f: s * (1 - MIXED_THEORY - MIXED_TOF) for f, s in mix.items()}
            mix.update(theory=MIXED_THEORY, tof=MIXED_TOF)
        fmt_counts = _largest_remainder(n, mix)
    else:
        fmt = {"fib": "numerical", "mtf": "match", "tof": "tof", "theory": "theory"}.get(qt, "standard")
        fmt_counts = {fmt: n}

    try:
        fixed = int(difficulty_level or 0)
    except (TypeError, ValueError):
        fixed = 0
    if 1 <= fixed <= 5:
        levels = [fixed] * n
    else:
        dc = _largest_remainder(n, DIFFICULTY_MIX[exam])
        levels = [lvl for lvl in sorted(dc) for _ in range(dc[lvl])]

    # A case passage carries exactly 3 sub-questions; leftover case slots become standard items.
    if "case_based" in fmt_counts:
        c = fmt_counts["case_based"]
        fmt_counts["standard"] = fmt_counts.get("standard", 0) + c % 3
        fmt_counts["case_based"] = c - c % 3

    rng = random.Random(f"{exam}:{n}:{qt}:{fixed}")
    formats = [f for f in fmt_counts for _ in range(fmt_counts[f]) if f != "case_based"]
    rng.shuffle(formats)
    rng.shuffle(levels)
    slots = [{"format": f, "question_type": FORMAT_TYPE[f], "difficulty_level": levels[i]} for i, f in enumerate(formats)]
    for g in range(fmt_counts.get("case_based", 0) // 3):  # case groups go last, 3 contiguous slots each
        base = len(slots)
        for j in range(3):
            slots.append({"format": "case_based", "question_type": "mcq",
                          "difficulty_level": levels[base + j], "case_group": g + 1})
    return slots


def rebalance_difficulty(items: List[Dict[str, Any]], exam_target: Optional[str]) -> List[Dict[str, Any]]:
    """
    In place: re-assign ``difficulty_level`` so the set matches the exam's mix, keeping the planner's
    order (a slot rated harder never ends up easier than one rated easier). Theory/tof slots are
    capped at 3 -- they are answered in a sentence or two.
    """
    if not items:
        return items
    exam = exam_key(exam_target)
    counts = _largest_remainder(len(items), DIFFICULTY_MIX[exam])
    levels = [lvl for lvl in sorted(counts) for _ in range(counts[lvl])]
    order = sorted(range(len(items)), key=lambda i: (int(items[i].get("difficulty_level") or 3), i))
    for rank, i in enumerate(order):
        lvl = levels[rank]
        if str(items[i].get("question_type") or "") in ("theory", "tof"):
            lvl = min(lvl, 3)
        items[i]["difficulty_level"] = lvl
    return items


def slot_plan_block(slots: List[Dict[str, Any]]) -> str:
    lines = ["SLOT PLAN (write the items in this order; each slot's format and difficulty is a contract):"]
    i = 0
    while i < len(slots):
        s = slots[i]
        if s["format"] == "case_based":
            group = [x for x in slots if x.get("case_group") == s.get("case_group")]
            lines.append(f"  {i + 1}-{i + len(group)}. ONE case object (format=case_based) with {len(group)} sub-questions, "
                         f"difficulties {', '.join(str(x['difficulty_level']) for x in group)}")
            i += len(group)
            continue
        lines.append(f"  {i + 1}. format={s['format']} question_type={s['question_type']} difficulty={s['difficulty_level']}")
        i += 1
    return "\n".join(lines)
