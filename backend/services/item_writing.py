"""
Item-writing standard for generated questions (NEET / JEE / Board).

This module holds the *pedagogy* that the generation prompt was missing: what
each difficulty level must contain, the question archetypes real exam papers
use, and the rules for stems and distractors. It also provides a zero-token
"rigor gate" that catches the recall-style, give-away items that made the
bank feel generic, so only those items are sent back for a (cheap, cached)
rewrite.

Kept separate from ``llm_generation_service`` so content experts can tune the
standard without touching the pipeline code.
"""

import json
import os
import re
from typing import Any, Dict, List, Optional

# ---------------------------------------------------------------------------
# Prompt blocks (plain strings, no f-string escaping; stable for prompt caching)
# ---------------------------------------------------------------------------

RIGOR_LADDER = """
================================================================================
RIGOR LADDER (difficulty_level is a CONTRACT, not a label):
================================================================================
L1 Recall      - one exact NCERT idea (a law, a condition, a direction), never trivia. Only when difficulty_level = 1.
L2 Apply       - one concept, one step, in a situation or with numbers the textbook does not use; at least one
                 distractor models a real slip (sign, factor 2, wrong mass).
L3 NEET        - >= 2 linked ideas OR >= 2 reasoning steps. The student must interpret something
                 (a scenario, statement set, graph described in words, limiting case). ~60-75 s.
L4 JEE Main    - >= 2 concepts integrated, 2-4 steps. Data arrives in a non-obvious form (ratios,
                 relative change, a graph/table, an intermediate quantity to find first). ~2 min.
L5 JEE Adv     - >= 3 steps across >= 2 concepts; a non-standard model, special/limiting case or
                 "how does X change when..." analysis. No plug-and-chug. ~3-4 min.
DEPTH LEVERS (L3 needs >= 1, L4 >= 2, L5 >= 3; name them in design.levers):
  combine   - two laws/subtopics must both be used (e.g. friction + kinematics, momentum + energy)
  hidden    - an intermediate quantity must be found first; it is not asked for directly
  form      - data arrives as a ratio, relative change, graph/table described in words, or symbols only
  condition - a limiting/special case or a change mid-problem (string snaps, surface turns rough, lift decelerates)
  model     - a real or experimental situation the student must translate (choose system, frame, FBD)
  trap      - a step where the hasty method gives one of the distractors
BANNED for difficulty_level >= 2 (these are what make a bank look amateur):
- "What is the SI unit / dimension / formula of ...", "Define ...", "... is called / known as",
  "Who discovered / proposed ...", "Which of the following is a vector/scalar".
- Single-substitution numericals at difficulty >= 3 (every value given, one formula, one step).
- Copying a textbook sentence and blanking a word; "who said / who discovered / in which year".
- A textbook worked example with only the numbers changed (e.g. plain Atwood tension, v proportional to sqrt(R)).
"""

ARCHETYPES = """
================================================================================
ARCHETYPES (vary them; no archetype more than ceil(N/3) times in one response):
================================================================================
MCQ: statement-analysis (I/II/III, pick the correct set) | assertion-reason | graph or table
     interpretation (describe axes/points in words) | proportional reasoning ("X doubled, Y halved,
     Z becomes?") | limiting / special case | multi-step numerical with a hidden intermediate |
     compare-and-rank 3-4 cases | misconception diagnosis ("A student argues ...; the flaw is")
     | experimental reading / error analysis | "what changes" scenario.
TOF: target one well-known misconception or a subtle qualifier (always/only/independent of).
     Mix True and False roughly evenly; a False statement must sound plausible.
MTF: 4 rows, each a different concept; every right-column entry must look plausible for >= 2 rows;
     the 4 options are distinct permutations differing in >= 2 pairs.
THEORY: "why / how / compare / predict", never "define" at L >= 2; the model answer links >= 2
     ideas at L >= 3 and fits in 2-3 spoken sentences.
"""

ITEM_RULES = """
================================================================================
ITEM-WRITING RULES (every question):
================================================================================
STEM
- Self-contained: all data with units and realistic values; no reference to "the figure" unless
  the figure is fully described in words.
- New context: change the setting and numbers from textbook examples while staying inside NCERT
  scope. Never reproduce a textbook or exemplar question.
- Positive phrasing; if a negative is essential write NOT / INCORRECT in capitals.
- Exactly one answer an expert would defend. No clue words shared only with the key.
- Geometry must be unambiguous: state which way an incline faces, the side of a pulley, the direction
  of every acceleration relative to the body (e.g. "the incline rises to the left; the wedge is pushed
  to the right, towards the incline's face"). If the answer changes with orientation, say it in words.
- Conceptual items: every distractor must be clearly wrong on a careful reading, not a rewording of the
  key or a statement a student could defend with the textbook.
DISTRACTORS (mcq / mtf options)
- Every wrong option is the result of ONE specific, realistic student error (sign slip, factor 2,
  sin/cos swap, wrong frame, unit slip, textbook misconception). Name each in design.traps.
- Options are parallel in grammar, length, precision and units. Any option position may hold the key.
- The key must not be the longest or most hedged option, and must not restate the reasoning.
- Never "all of the above", "none of the above" or "both (a) and (b)" (statement-set archetype
  uses "I and II only" style options instead).
SOLVE BEFORE OPTIONS: write design.work (the actual solution to the final value) BEFORE the options.
The key must equal that result; each distractor must be the value produced by one named trap.
EXPLANATIONS teach: summary (the idea in one line), definition (the law/formula used), steps (every
substitution shown with units), common_mistake (name the trap behind each wrong option by its text,
never by letter or position -- options are re-ordered after writing).
SELF-CHECK before output: re-solve each item cold from the stem; confirm the key, confirm every trap
is actually wrong, confirm the item meets its RIGOR LADDER level. Rewrite anything that fails.
"""

DESIGN_FIELD_SPEC = """
================================================================================
DESIGN FIRST (plan-then-write, keep it terse):
================================================================================
Each question object STARTS with a `design` object, written before the question itself:
  "design": {"archetype": "<one archetype name>", "concepts": ["<concept 1>", "<concept 2>"],
             "levers": ["<lever>", ...], "steps": <int reasoning steps>,
             "work": "<compact solution to the final value; formulas ok; <= 35 words>",
             "calc": "<numeric items only: ONE arithmetic expression that evaluates to the key, e.g.
                      'sqrt(45*10*2)' or '(30-0.25*20)/5*2'; use sqrt, sind/cosd/tand (degrees), pi, ^;
                      numbers only, no variables, no units; empty string for non-numeric items>",
             "traps": ["<distractor text>: <error it models>", ...]}
The app evaluates design.calc and rejects the item if it does not equal the key, so compute carefully.
Keep it terse. concepts/levers/steps must satisfy the RIGOR LADDER for the item's difficulty_level.
"""

# A genuine L3 anchor. json.dumps keeps LaTeX backslashes valid JSON (\\sin), which
# also teaches the model to emit parseable escapes. The key is option 3, not option 1,
# so the example does not teach answer-position bias.
_ANCHOR_EXAMPLE = [{
    "design": {
        "archetype": "compare-and-rank",
        "concepts": ["complementary launch angles give equal range", "T proportional to sin(theta), H to sin^2(theta)"],
        "levers": ["combine", "trap"],
        "steps": 3,
        "work": "sin60 = sin120 so R equal; T ratio sin30:sin60 = 1:sqrt3; H ratio sin^2 30:sin^2 60 = 1:3",
        "calc": "",
        "traps": ["heights 1:sqrt3: takes H proportional to sin(theta)",
                  "equal times of flight: assumes equal range means equal flight time",
                  "ranges sqrt3:1: takes range proportional to cos(theta)"],
    },
    "format": "standard",
    "question_text": "Two identical balls are projected simultaneously from the same point on level ground with equal speeds, one at $30^\\circ$ and the other at $60^\\circ$ to the horizontal. Neglecting air resistance, which option correctly compares the $30^\\circ$ ball to the $60^\\circ$ ball?",
    "question_type": "mcq",
    "subtopic_id": "S1",
    "section_label": "Section B",
    "section_index": 1,
    "difficulty_level": 3,
    "question_data": {
        "options": [
            "Equal ranges; times of flight $1:\\sqrt{3}$; maximum heights $1:\\sqrt{3}$",
            "Equal ranges; equal times of flight; maximum heights $1:3$",
            "Equal ranges; times of flight $1:\\sqrt{3}$; maximum heights $1:3$",
            "Ranges $\\sqrt{3}:1$; times of flight $1:\\sqrt{3}$; maximum heights $1:3$",
        ],
        "correct_answer": "Equal ranges; times of flight $1:\\sqrt{3}$; maximum heights $1:3$",
    },
    "correct_answer": "C",
    "explanation": {
        "summary": "Complementary angles share the range; flight time scales with $\\sin\\theta$ and height with $\\sin^2\\theta$.",
        "definition": "$R = \\frac{u^2 \\sin 2\\theta}{g}$, $T = \\frac{2u\\sin\\theta}{g}$, $H = \\frac{u^2\\sin^2\\theta}{2g}$.",
        "steps": [
            {"step_number": 1, "title": "Range", "text": "$\\sin 60^\\circ = \\sin 120^\\circ$, so the ranges are equal."},
            {"step_number": 2, "title": "Time of flight", "text": "$T_{30}:T_{60} = \\sin 30^\\circ : \\sin 60^\\circ = 1:\\sqrt{3}$."},
            {"step_number": 3, "title": "Maximum height", "text": "$H_{30}:H_{60} = \\sin^2 30^\\circ : \\sin^2 60^\\circ = \\frac{1}{4}:\\frac{3}{4} = 1:3$."},
        ],
        "common_mistake": "Assuming equal range implies equal flight time, or scaling height with $\\sin\\theta$ instead of $\\sin^2\\theta$.",
    },
    "required_keywords": ["projectile_range", "complementary_angles", "time_of_flight", "maximum_height"],
}, {
    "design": {
        "archetype": "multi-step numerical with a hidden intermediate",
        "concepts": ["connected bodies with kinetic friction", "kinematics after a condition change"],
        "levers": ["combine", "hidden", "condition"],
        "steps": 4,
        "work": "a = (30 - 0.25*20)/5 = 5; v(2 s) = 10; after snap A decelerates at mu*g = 2.5; s = 10^2/(2*2.5) = 20 m",
        "calc": "((30-0.25*20)/5*2)^2/(2*0.25*10)",
        "traps": ["9.8 m: friction on total mass in phase 1 (a = 3.5, v = 7)", "10 m: keeps a = 5 as the deceleration",
                  "28.8 m: ignores friction in phase 1 (a = 6, v = 12)"],
    },
    "format": "standard",
    "question_text": "Block A of mass $2\\,\\text{kg}$ on a rough horizontal table ($\\mu_k = 0.25$) is tied by a light string over a smooth pulley at the edge to block B of mass $3\\,\\text{kg}$ hanging freely. The system is released from rest and the string snaps after $2\\,\\text{s}$. How far does A slide on the table after the string snaps? (Take $g = 10\\,\\text{m s}^{-2}$; A does not reach the pulley.)",
    "question_type": "mcq",
    "subtopic_id": "S2",
    "section_label": "Section B",
    "section_index": 1,
    "difficulty_level": 4,
    "question_data": {
        "options": ["$9.8\\,\\text{m}$", "$10\\,\\text{m}$", "$20\\,\\text{m}$", "$28.8\\,\\text{m}$"],
        "correct_answer": "$20\\,\\text{m}$",
    },
    "correct_answer": "C",
    "explanation": {
        "summary": "Find the common acceleration with friction, the speed at the snap, then the friction-only deceleration of A.",
        "definition": "Connected bodies share one acceleration; after the string snaps only kinetic friction acts on A.",
        "steps": [
            {"step_number": 1, "title": "Common acceleration", "text": "$a = \\frac{m_B g - \\mu_k m_A g}{m_A + m_B} = \\frac{30 - 5}{5} = 5\\,\\text{m s}^{-2}$."},
            {"step_number": 2, "title": "Speed at the snap", "text": "$v = a t = 10\\,\\text{m s}^{-1}$."},
            {"step_number": 3, "title": "Deceleration of A", "text": "Only friction acts: $a' = \\mu_k g = 2.5\\,\\text{m s}^{-2}$."},
            {"step_number": 4, "title": "Sliding distance", "text": "$s = \\frac{v^2}{2a'} = \\frac{100}{5} = 20\\,\\text{m}$."},
        ],
        "common_mistake": "Using friction on both blocks, or keeping the pre-snap acceleration after the string snaps.",
    },
    "required_keywords": ["connected_bodies", "kinetic_friction", "string_snaps", "kinematics"],
}]


def anchor_example_json() -> str:
    # section fields are assigned by type in post-processing; leaving them out keeps the prompt lean
    lean = [{k: v for k, v in ex.items() if k not in ("section_label", "section_index")} for ex in _ANCHOR_EXAMPLE]
    return json.dumps(lean, ensure_ascii=False, separators=(",", ":"))


def item_writing_blocks() -> str:
    """All pedagogy blocks for the generation system prompt (byte-stable)."""
    return RIGOR_LADDER + ARCHETYPES + ITEM_RULES + DESIGN_FIELD_SPEC


def difficulty_directive(difficulty_level: Optional[int]) -> str:
    """User-prompt line that pins difficulty instead of letting the model drift down."""
    try:
        d = int(difficulty_level or 0)
    except (TypeError, ValueError):
        d = 0
    if 1 <= d <= 5:
        return (f"Every question MUST be difficulty_level {d} and meet RIGOR LADDER L{d} "
                f"(do not drift easier; an item below L{d} is a failure).")
    return ("Spread difficulty across L2-L5 with most items at L3-L4; each item must meet the "
            "RIGOR LADDER for the level it declares. Use L1 for at most 1 in 10 items.")


def style_anchor_block(anchors: List[Dict[str, Any]], covered_concepts: List[str]) -> str:
    """Compact user-prompt block: real exemplar items (style/difficulty reference) + concepts already in the bank."""
    lines: List[str] = []
    if anchors:
        lines.append("\nSTYLE ANCHORS - official exemplar items for this chapter. Match or exceed their depth; "
                     "never copy their scenario, numbers or wording:")
        for i, a in enumerate(anchors, 1):
            lines.append(f"  E{i}. {a}")
    if covered_concepts:
        lines.append("\nALREADY IN THE BANK - these concepts are well covered; test different ideas or combine "
                     "them in new ways, never re-ask them plainly: " + ", ".join(covered_concepts))
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Zero-token rigor gate
# ---------------------------------------------------------------------------

_RECALL_PATTERNS = [
    r"\bwhat\s+is\s+the\s+(?:s\.?\s?i\.?|standard)\s+unit\b",
    r"\b(?:s\.?\s?i\.?)\s+unit\s+of\b.*\?\s*$",
    r"\bwhat\s+is\s+the\s+(?:dimension(?:al\s+formula)?|formula)\s+(?:of|for)\b",
    r"^\s*define\b",
    r"^\s*what\s+is\s+meant\s+by\b",
    r"\b(?:is|are)\s+(?:called|known\s+as|termed)\s*[_.:?]*\s*$",
    r"\bwho\s+(?:discovered|proposed|gave|invented)\b",
    r"\bwhich\s+of\s+the\s+following\s+is\s+a\s+(?:vector|scalar)\s+quantity\b",
]
_RECALL_RE = [re.compile(p, re.IGNORECASE) for p in _RECALL_PATTERNS]
_CATCH_ALL_RE = re.compile(r"\b(?:all|none)\s+of\s+the\s+above\b|\bboth\s+\(?[a-d]\)?\s+and\s+\(?[a-d]\)?", re.IGNORECASE)


def _option_texts(item: Dict[str, Any]) -> List[str]:
    qd = item.get("question_data") if isinstance(item.get("question_data"), dict) else {}
    opts = qd.get("options") or item.get("options") or []
    out = []
    for o in opts if isinstance(opts, list) else []:
        out.append(str(o.get("text", "") if isinstance(o, dict) else o))
    return out


def _key_text(item: Dict[str, Any], options: List[str]) -> str:
    qd = item.get("question_data") if isinstance(item.get("question_data"), dict) else {}
    key = str(qd.get("correct_answer") or item.get("correct_answer") or "").strip()
    if len(key) == 1 and key.upper() in "ABCD" and ord(key.upper()) - 65 < len(options):
        return options[ord(key.upper()) - 65]
    return key


def _squash(s: str) -> str:
    return re.sub(r"\s+", "", s).lower()


def rigor_issues(item: Dict[str, Any], target_difficulty: Optional[int] = None) -> List[str]:
    """
    Hard rigor defects in a raw generated item (before post-processing).

    Returns short, actionable reasons; an empty list means the item passes. Only
    defects worth a rewrite are reported -- a missing ``design`` block alone is not
    one (we never pay tokens just for bookkeeping).
    """
    issues: List[str] = []
    q_type = str(item.get("question_type") or "mcq").lower()
    stem = str(item.get("question_text") or "")
    try:
        level = int(item.get("difficulty_level") or target_difficulty or 3)
    except (TypeError, ValueError):
        level = 3
    if target_difficulty:
        try:
            level = max(level, int(target_difficulty))
        except (TypeError, ValueError):
            pass

    if level >= 2 and any(r.search(stem) for r in _RECALL_RE):
        issues.append(f"pure recall stem is below L{level}; rebuild it around application or reasoning")

    design = item.get("design") if isinstance(item.get("design"), dict) else None
    if design and level >= 3 and q_type in ("mcq", "mtf", "theory"):
        concepts = design.get("concepts") or []
        try:
            steps = int(design.get("steps") or 0)
        except (TypeError, ValueError):
            steps = 0
        if len(concepts) < 2 and steps < 2:
            issues.append(f"design shows 1 concept / {steps} step, L{level} needs >= 2 ideas or steps")
        levers = design.get("levers")
        if isinstance(levers, list) and q_type in ("mcq", "mtf") and len(levers) < level - 2:
            issues.append(f"only {len(levers)} depth lever(s); L{level} needs >= {level - 2}")

    fmt = str(item.get("format") or "standard").lower()
    if q_type == "mcq":
        opts = _option_texts(item)
        if opts:
            if any(_CATCH_ALL_RE.search(o) for o in opts):
                issues.append("uses 'all/none of the above' style option")
            if len({_squash(o) for o in opts}) < len(opts):
                issues.append("duplicate options")
            key = _key_text(item, opts)
            others = [len(o) for o in opts if _squash(o) != _squash(key)]
            if fmt not in ("assertion_reason", "statement_set") and key and others and len(key) > 25 \
                    and len(key) > 1.8 * (sorted(others)[len(others) // 2] or 1):
                issues.append("key is conspicuously longer than the distractors (give-away)")
        if fmt == "assertion_reason" and not re.search(r"assertion", stem, re.I):
            issues.append("assertion_reason item needs 'Assertion (A): ...' and 'Reason (R): ...' in question_text")
        if fmt == "statement_set" and len(re.findall(r"(?:^|\n|\s)(?:I|II|III|IV)[\.\):]", stem)) < 3:
            issues.append("statement_set item needs at least 3 statements labelled I, II, III in question_text")
    elif q_type == "fib":
        qd = item.get("question_data") if isinstance(item.get("question_data"), dict) else {}
        blanks = qd.get("blanks") or []
        if not blanks or not isinstance(blanks[0], dict) or not str(blanks[0].get("correct") or "").strip():
            issues.append("numerical item needs question_data.blanks[0].correct")
        elif fmt == "numerical":
            from backend.services.numeric_check import number_from_text
            if number_from_text(blanks[0].get("correct")) is None:
                issues.append("numerical answer must be a plain number")
        if "[1]" not in stem:
            issues.append("numerical stem must contain the blank marker [1]")

    from backend.services.numeric_check import check_item
    issues.extend(check_item(item))
    return issues


def rigor_upgrade_enabled() -> bool:
    return os.getenv("GEN_RIGOR_UPGRADE", "1").strip().lower() not in ("0", "false", "no", "off")


def build_upgrade_prompt(failing: List[Dict[str, Any]]) -> str:
    """Follow-up user turn asking for rewrites of only the failing items (same conversation => cached prefix)."""
    lines = [
        "Your items below failed the RIGOR LADDER / ITEM-WRITING RULES. Rewrite ONLY these, keeping each one's "
        "question_type, subtopic_id and difficulty_level, following every rule in the system prompt.",
        "Return a JSON array with exactly one rewritten question object per item, in the same order.",
    ]
    for i, f in enumerate(failing, 1):
        lines.append(f"R{i}. issues: {'; '.join(f['issues'])} | stem: {str(f['item'].get('question_text', ''))[:220]}")
    return "\n".join(lines)
